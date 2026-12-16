from datetime import datetime, timedelta
import random
from .extensions import db
from .models import User, Department, Category, Ticket, TicketComment, TicketHistory, SLAEvent
from .services.sla import seed_policies

DEPARTMENTS = ["IT Support", "Finance", "Human Resources", "Operations", "Sales"]
CATEGORIES = ["Hardware", "Software", "Network", "Access & Accounts", "Email & Collaboration", "Printing"]
TITLES = [
    ("Cannot connect to office Wi-Fi", "Network"),
    ("Laptop running slowly after update", "Hardware"),
    ("Microsoft 365 sign-in issue", "Email & Collaboration"),
    ("Request access to shared drive", "Access & Accounts"),
    ("Printer queue stuck", "Printing"),
    ("VPN connection timeout", "Network"),
    ("Application crashes on launch", "Software"),
    ("New starter account setup", "Access & Accounts"),
    ("Monitor not detected by workstation", "Hardware"),
    ("Mailbox quota warning", "Email & Collaboration"),
]


def seed_demo_data(force=False):
    if Ticket.query.count() and not force:
        return {"tickets": Ticket.query.count(), "created": False}
    if force:
        TicketComment.query.delete(); TicketHistory.query.delete(); SLAEvent.query.delete(); Ticket.query.delete()
    for name in DEPARTMENTS:
        if not Department.query.filter_by(name=name).first(): db.session.add(Department(name=name))
    for name in CATEGORIES:
        if not Category.query.filter_by(name=name).first(): db.session.add(Category(name=name))
    db.session.flush()
    users = [
        ("DeskOps Administrator", "admin@deskops.local", "Admin", "IT Support", "DeskOps@123"),
        ("Alex Morgan", "agent@deskops.local", "Agent", "IT Support", "Agent@123"),
        ("Jordan Lee", "agent2@deskops.local", "Agent", "IT Support", "Agent@123"),
        ("Taylor Singh", "agent3@deskops.local", "Agent", "IT Support", "Agent@123"),
        ("Read Only Reviewer", "viewer@deskops.local", "Viewer", "Operations", "Viewer@123"),
    ]
    for name, email, role, dept, password in users:
        u = User.query.filter_by(email=email).first()
        if not u:
            u = User(name=name, email=email, role=role.lower(), department_id=Department.query.filter_by(name=dept).first().id)
            u.set_password(password); db.session.add(u)
    db.session.flush()
    seed_policies()
    db.session.flush()
    if Ticket.query.count() == 0:
        rng = random.Random(42)
        dept_ids = [d.id for d in Department.query.all()]
        cats = {c.name: c.id for c in Category.query.all()}
        agents = User.query.filter_by(role="agent").all()
        names = ["Maya Patel", "Daniel Smith", "Aisha Khan", "Noah Brown", "Sara Ahmed", "Liam Wilson", "Zoya Ali", "Ethan Clark"]
        now = datetime.utcnow()
        for i in range(1, 1201):
            title, category = rng.choice(TITLES)
            priority = rng.choices(["P1", "P2", "P3", "P4"], weights=[5, 15, 50, 30])[0]
            status = rng.choices(["New", "Assigned", "In Progress", "Pending User", "Pending Vendor", "Resolved", "Closed"], weights=[8, 12, 18, 8, 4, 25, 25])[0]
            age_hours = rng.randint(1, 24 * 35)
            created = now - timedelta(hours=age_hours)
            assigned = rng.choice(agents) if rng.random() > .16 else None
            resolved = created + timedelta(minutes=rng.randint(1, max(1, age_hours * 60))) if status in ("Resolved", "Closed") else None
            first = created + timedelta(minutes=rng.randint(1, max(1, min(600, age_hours * 60)))) if status != "New" and rng.random() > .12 else None
            t = Ticket(ticket_key=f"DOP-{i:05d}", title=title, description=f"Synthetic demonstration incident #{i}. The requester reports: {title.lower()}. Please investigate, document troubleshooting and update the ticket status.", requester_name=rng.choice(names), requester_email=f"requester{i}@example.test", department_id=rng.choice(dept_ids), category_id=cats[category], priority=priority, status=status, assignee_id=assigned.id if assigned else None, created_at=created, updated_at=created + timedelta(minutes=rng.randint(5, 120)), first_response_at=first, resolved_at=resolved, resolution_notes="Demonstration resolution: issue diagnosed and service restored." if resolved else "", is_synthetic=True)
            db.session.add(t)
    db.session.commit()
    return {"tickets": Ticket.query.count(), "created": True}
