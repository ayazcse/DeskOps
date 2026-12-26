from datetime import datetime, timedelta
from functools import wraps
from io import BytesIO
import pandas as pd
from uuid import uuid4
from urllib.parse import urlsplit
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, send_file, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func, case, or_
from .extensions import db
from .models import User, Department, Category, Ticket, TicketComment, TicketHistory, SLAEvent, SLAPolicy
from .services.sla import snapshot, format_minutes, PAUSED_STATUSES

main_bp = Blueprint("main", __name__)
auth_bp = Blueprint("auth", __name__)
ticket_bp = Blueprint("tickets", __name__)
report_bp = Blueprint("reports", __name__)

STATUSES = ["New", "Assigned", "In Progress", "Pending User", "Pending Vendor", "Resolved", "Closed"]
PRIORITIES = ["P1", "P2", "P3", "P4"]

def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles: abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return decorator

def record_change(ticket, field, old, new):
    db.session.add(TicketHistory(ticket=ticket, user_id=current_user.id, field=field, old_value=str(old or ""), new_value=str(new or "")))

def get_ticket_or_404(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if current_user.role == "agent" and ticket.assignee_id not in (None, current_user.id): abort(403)
    return ticket

def sla_badge(ticket):
    s = snapshot(ticket)
    if s["breached"]: return "Breached"
    if s["paused"]: return "Paused"
    if ticket.status in ("Resolved", "Closed"): return "Met"
    return "On track"

@main_bp.get("/")
@login_required
def dashboard():
    tickets = Ticket.query.all()
    if current_user.role == "agent": tickets = [t for t in tickets if t.assignee_id in (None, current_user.id)]
    total = len(tickets)
    open_tickets = [t for t in tickets if t.status not in ("Resolved", "Closed")]
    critical = [t for t in tickets if t.priority == "P1" and t.status not in ("Resolved", "Closed")]
    breached = [t for t in open_tickets if snapshot(t)["breached"]]
    resolved = [t for t in tickets if t.resolved_at]
    resolution_hours = [(t.resolved_at - t.created_at).total_seconds()/3600 for t in resolved]
    compliance_den = len([t for t in tickets if t.status in ("Resolved", "Closed")])
    compliance_num = len([t for t in tickets if t.status in ("Resolved", "Closed") and not snapshot(t)["breached"]])
    compliance = round(100 * compliance_num / compliance_den, 1) if compliance_den else 100.0
    status_counts = {s: sum(1 for t in tickets if t.status == s) for s in STATUSES}
    priority_counts = {p: sum(1 for t in tickets if t.priority == p) for p in PRIORITIES}
    category_counts = {}
    for t in tickets: category_counts[t.category.name if t.category else "Uncategorised"] = category_counts.get(t.category.name if t.category else "Uncategorised", 0) + 1
    recent = sorted(tickets, key=lambda t: t.created_at, reverse=True)[:8]
    last_7 = []
    for delta in range(6, -1, -1):
        day = (datetime.utcnow() - timedelta(days=delta)).date()
        last_7.append({"label": day.strftime("%d %b"), "count": sum(1 for t in tickets if t.created_at.date() == day)})
    return render_template("dashboard.html", total=total, open_count=len(open_tickets), critical=len(critical), breached=len(breached), compliance=compliance,
        avg_resolution=round(sum(resolution_hours)/len(resolution_hours), 1) if resolution_hours else 0,
        pending=sum(1 for t in tickets if t.status.startswith("Pending")), resolved_count=len(resolved),
        status_counts=status_counts, priority_counts=priority_counts, category_counts=category_counts, recent=recent,
        last_7=last_7, sla_badge=sla_badge)

@main_bp.get("/users")
@roles_required("admin")
def users():
    return render_template("users.html", users=User.query.order_by(User.name).all())

@main_bp.post("/users/create")
@roles_required("admin")
def create_user():
    name, email, role = request.form.get("name", "").strip(), request.form.get("email", "").strip().lower(), request.form.get("role", "agent")
    password = request.form.get("password", "")
    if not name or not email or len(password) < 10 or role not in ("admin", "agent", "viewer"):
        flash("Enter valid details. Password must be at least 10 characters.", "danger"); return redirect(url_for("main.users"))
    if User.query.filter_by(email=email).first(): flash("Email already exists.", "danger"); return redirect(url_for("main.users"))
    u = User(name=name, email=email, role=role); u.set_password(password); db.session.add(u); db.session.commit()
    flash("User created.", "success"); return redirect(url_for("main.users"))

@main_bp.route("/sla-policies", methods=["GET", "POST"])
@roles_required("admin")
def sla_policies():
    policies = SLAPolicy.query.order_by(SLAPolicy.priority).all()
    if request.method == "POST":
        for policy in policies:
            try:
                response = int(request.form.get(f"response_{policy.priority}", policy.response_minutes))
                resolution = int(request.form.get(f"resolution_{policy.priority}", policy.resolution_minutes))
            except (TypeError, ValueError):
                flash("SLA targets must be whole numbers of minutes.", "danger")
                return redirect(url_for("main.sla_policies"))
            if response < 1 or resolution < response or resolution > 525600:
                flash(f"Invalid targets for {policy.priority}. Resolution must be at least response and no more than 365 days.", "danger")
                return redirect(url_for("main.sla_policies"))
            policy.response_minutes = response
            policy.resolution_minutes = resolution
        db.session.commit()
        flash("SLA policies updated. Existing tickets use the current policy values.", "success")
        return redirect(url_for("main.sla_policies"))
    return render_template("sla_policies.html", policies=policies)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated: return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower(); password = request.form.get("password", "")
        user = User.query.filter_by(email=email, active=True).first()
        if user and user.check_password(password):
            login_user(user, remember=False)
            next_url = request.args.get("next", "")
            parsed = urlsplit(next_url)
            if parsed.scheme or parsed.netloc or not parsed.path.startswith("/") or parsed.path.startswith("//") or "\\\\" in next_url:
                next_url = ""
            return redirect(next_url or url_for("main.dashboard"))
        flash("Email or password is incorrect.", "danger")
    return render_template("login.html")

@auth_bp.post("/logout")
@login_required
def logout(): logout_user(); flash("You have been signed out.", "info"); return redirect(url_for("auth.login"))

@ticket_bp.get("/")
@login_required
def index():
    q = Ticket.query
    if current_user.role == "agent": q = q.filter((Ticket.assignee_id == current_user.id) | (Ticket.assignee_id.is_(None)))
    search = request.args.get("q", "").strip()
    priority = request.args.get("priority", "")
    status = request.args.get("status", "")
    if search: q = q.filter(or_(Ticket.ticket_key.ilike(f"%{search}%"), Ticket.title.ilike(f"%{search}%"), Ticket.requester_name.ilike(f"%{search}%")))
    if priority in PRIORITIES: q = q.filter_by(priority=priority)
    if status in STATUSES: q = q.filter_by(status=status)
    tickets = q.order_by(Ticket.created_at.desc()).limit(500).all()
    return render_template("tickets.html", tickets=tickets, q=search, priority=priority, status=status, sla_badge=sla_badge)

@ticket_bp.route("/new", methods=["GET", "POST"])
@roles_required("admin", "agent")
def create():
    if request.method == "POST":
        title = request.form.get("title", "").strip(); description = request.form.get("description", "").strip(); requester = request.form.get("requester_name", "").strip()
        priority = request.form.get("priority", "P3"); status = request.form.get("status", "New")
        if not title or not description or not requester or priority not in PRIORITIES or status not in STATUSES:
            flash("Please complete all required fields.", "danger")
        else:
            try:
                department_id = int(request.form["department_id"]) if request.form.get("department_id") else None
                category_id = int(request.form["category_id"]) if request.form.get("category_id") else None
                assignee_id = int(request.form["assignee_id"]) if request.form.get("assignee_id") else None
            except (TypeError, ValueError):
                abort(400)
            if len(title) > 180 or len(description) > 10000 or len(requester) > 100:
                flash("Please keep the title, description and requester name within the allowed length.", "danger")
                return redirect(url_for("tickets.create"))
            if department_id is not None and not db.session.get(Department, department_id):
                abort(400)
            if category_id is not None and not db.session.get(Category, category_id):
                abort(400)
            if assignee_id is not None:
                assignee = User.query.filter_by(id=assignee_id, role="agent", active=True).first()
                if not assignee or (current_user.role == "agent" and assignee.id != current_user.id):
                    abort(400)
            ticket = Ticket(ticket_key=f"DOP-{uuid4().hex[:8].upper()}", title=title, description=description, requester_name=requester, requester_email=request.form.get("requester_email", "").strip()[:160],
                department_id=department_id, category_id=category_id, priority=priority, status=status,
                assignee_id=assignee_id, is_synthetic=False)
            db.session.add(ticket); db.session.flush()
            record_change(ticket, "created", "", "Ticket created")
            if ticket.status in PAUSED_STATUSES: ticket.sla_paused_at = datetime.utcnow()
            db.session.commit(); flash(f"Ticket {ticket.ticket_key} created.", "success"); return redirect(url_for("tickets.detail", ticket_id=ticket.id))
    return render_template("ticket_form.html", ticket=None, departments=Department.query.all(), categories=Category.query.all(), agents=User.query.filter_by(role="agent", active=True).all(), statuses=STATUSES, priorities=PRIORITIES)

@ticket_bp.get("/<int:ticket_id>")
@login_required
def detail(ticket_id):
    ticket = get_ticket_or_404(ticket_id)
    return render_template("ticket_detail.html", ticket=ticket, sla=snapshot(ticket), format_minutes=format_minutes, statuses=STATUSES, priorities=PRIORITIES, agents=User.query.filter_by(role="agent", active=True).all())

@ticket_bp.post("/<int:ticket_id>/update")
@roles_required("admin", "agent")
def update(ticket_id):
    ticket = get_ticket_or_404(ticket_id)
    if current_user.role == "agent" and ticket.assignee_id not in (None, current_user.id): abort(403)
    changes = []
    new_status = request.form.get("status", ticket.status)
    new_priority = request.form.get("priority", ticket.priority)
    new_assignee = request.form.get("assignee_id") or None
    if new_status not in STATUSES or new_priority not in PRIORITIES: abort(400)
    if current_user.role == "agent" and new_assignee and int(new_assignee) != current_user.id: abort(403)
    if new_status != ticket.status:
        old = ticket.status; record_change(ticket, "status", old, new_status)
        if old not in PAUSED_STATUSES and new_status in PAUSED_STATUSES:
            ticket.sla_paused_at = datetime.utcnow(); db.session.add(SLAEvent(ticket_id=ticket.id, event_type="paused", details=f"SLA paused: {new_status}"))
        elif old in PAUSED_STATUSES and new_status not in PAUSED_STATUSES and ticket.sla_paused_at:
            ticket.sla_paused_minutes_total += max(0, int((datetime.utcnow() - ticket.sla_paused_at).total_seconds() // 60)); ticket.sla_paused_at = None
            db.session.add(SLAEvent(ticket_id=ticket.id, event_type="resumed", details=f"SLA resumed: {new_status}"))
        ticket.status = new_status
        if new_status in ("Resolved", "Closed") and not ticket.resolved_at: ticket.resolved_at = datetime.utcnow()
        if new_status not in ("Resolved", "Closed"): ticket.resolved_at = None
    if new_priority != ticket.priority: record_change(ticket, "priority", ticket.priority, new_priority); ticket.priority = new_priority
    try:
        assignee_id = int(new_assignee) if new_assignee else None
    except (TypeError, ValueError):
        abort(400)
    if assignee_id is not None:
        assignee = User.query.filter_by(id=assignee_id, role="agent", active=True).first()
        if not assignee:
            abort(400)
        if current_user.role == "agent" and assignee.id != current_user.id:
            abort(403)
    if assignee_id != ticket.assignee_id:
        old_assignee = ticket.assignee.name if ticket.assignee else "Unassigned"
        new_assignee_name = assignee.name if assignee_id is not None else "Unassigned"
        record_change(ticket, "assignee", old_assignee, new_assignee_name)
        ticket.assignee_id = assignee_id
    if request.form.get("first_response") == "yes" and not ticket.first_response_at:
        ticket.first_response_at = datetime.utcnow(); record_change(ticket, "first_response", "", "First response recorded")
    notes = request.form.get("resolution_notes", "").strip()
    if len(notes) > 5000: abort(400)
    if notes: ticket.resolution_notes = notes
    ticket.updated_at = datetime.utcnow(); db.session.commit(); flash("Ticket updated.", "success")
    return redirect(url_for("tickets.detail", ticket_id=ticket.id))

@ticket_bp.post("/<int:ticket_id>/comment")
@roles_required("admin", "agent")
def comment(ticket_id):
    ticket = get_ticket_or_404(ticket_id); body = request.form.get("body", "").strip()
    if not body: flash("Comment cannot be empty.", "danger")
    elif len(body) > 5000: flash("Comments must be 5,000 characters or fewer.", "danger")
    else: db.session.add(TicketComment(ticket=ticket, user_id=current_user.id, body=body)); db.session.commit(); flash("Comment added.", "success")
    return redirect(url_for("tickets.detail", ticket_id=ticket.id))

@ticket_bp.post("/<int:ticket_id>/delete")
@roles_required("admin")
def delete(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    SLAEvent.query.filter_by(ticket_id=ticket.id).delete(synchronize_session=False)
    db.session.delete(ticket); db.session.commit(); flash("Ticket deleted.", "info"); return redirect(url_for("tickets.index"))

@report_bp.get("/")
@roles_required("admin", "viewer")
def index():
    tickets = Ticket.query.order_by(Ticket.created_at.desc()).all()
    rows = []
    for t in tickets:
        s = snapshot(t)
        rows.append({"Ticket ID": t.ticket_key, "Title": t.title, "Requester": t.requester_name, "Department": t.department.name if t.department else "", "Category": t.category.name if t.category else "", "Priority": t.priority, "Status": t.status, "Assignee": t.assignee.name if t.assignee else "Unassigned", "Created At": t.created_at, "First Response At": t.first_response_at, "Resolved At": t.resolved_at, "SLA Status": "Breached" if s["breached"] else ("Paused" if s["paused"] else "On track"), "Synthetic Data": t.is_synthetic})
    return render_template("reports.html", total=len(rows), breached=sum(1 for x in rows if x["SLA Status"] == "Breached"), rows=rows[:100])

@report_bp.get("/export.xlsx")
@roles_required("admin", "viewer")
def export_xlsx():
    rows=[]
    for t in Ticket.query.order_by(Ticket.created_at.desc()).all():
        s=snapshot(t)
        rows.append({"Ticket ID":t.ticket_key,"Title":t.title,"Requester":t.requester_name,"Department":t.department.name if t.department else "","Category":t.category.name if t.category else "","Priority":t.priority,"Status":t.status,"Assignee":t.assignee.name if t.assignee else "Unassigned","Created At":t.created_at,"First Response At":t.first_response_at,"Resolved At":t.resolved_at,"Resolution Hours":round((t.resolved_at-t.created_at).total_seconds()/3600,2) if t.resolved_at else None,"SLA Status":"Breached" if s["breached"] else ("Paused" if s["paused"] else "On track"),"Synthetic Data":t.is_synthetic})
    df=pd.DataFrame(rows); out=BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Ticket Register")
        ws=writer.sheets["Ticket Register"]; ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
        from openpyxl.styles import Font, PatternFill, Alignment
        for cell in ws[1]: cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid", fgColor="142B45"); cell.alignment=Alignment(vertical="center")
        for col in ws.columns:
            letter=col[0].column_letter; ws.column_dimensions[letter].width=min(38,max(14,max(len(str(c.value or "")) for c in col)+2))
    out.seek(0); return send_file(out, as_attachment=True, download_name="DeskOps_Ticket_Register.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

@report_bp.get("/export.csv")
@roles_required("admin", "viewer")
def export_csv():
    rows = []
    for t in Ticket.query.order_by(Ticket.created_at.desc()).all():
        s = snapshot(t)
        rows.append({"ticket_id": t.ticket_key, "title": t.title, "requester": t.requester_name,
                     "department": t.department.name if t.department else "", "category": t.category.name if t.category else "",
                     "priority": t.priority, "status": t.status, "assignee": t.assignee.name if t.assignee else "Unassigned",
                     "created_at": t.created_at.isoformat(), "first_response_at": t.first_response_at.isoformat() if t.first_response_at else "",
                     "resolved_at": t.resolved_at.isoformat() if t.resolved_at else "", "sla_breached": s["breached"],
                     "is_synthetic": t.is_synthetic})
    out = BytesIO(pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig"))
    return send_file(out, as_attachment=True, download_name="DeskOps_Ticket_Register.csv", mimetype="text/csv")

@report_bp.get("/powerbi-data")
@roles_required("admin", "viewer")
def powerbi_data():
    rows=[]
    for t in Ticket.query.all():
        s=snapshot(t); rows.append({"ticket_id":t.ticket_key,"priority":t.priority,"status":t.status,"department":t.department.name if t.department else "","category":t.category.name if t.category else "","assignee":t.assignee.name if t.assignee else "Unassigned","created_at":t.created_at.isoformat(),"resolved_at":t.resolved_at.isoformat() if t.resolved_at else "","sla_breached":s["breached"],"is_synthetic":t.is_synthetic})
    return jsonify(rows)
