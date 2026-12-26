from app.extensions import db
from app.models import Ticket, User
from .conftest import login


def test_login_rejects_external_next_redirect(client):
    response = client.post(
        "/auth/login?next=https://attacker.example/phishing",
        data={"email": "admin@deskops.local", "password": "DeskOps@123"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].startswith("/")
    assert "attacker.example" not in response.headers["Location"]


def test_security_headers_are_present(client):
    response = client.get("/healthz")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_admin_cannot_assign_ticket_to_non_agent(client, app):
    login(client)
    with app.app_context():
        viewer_id = User.query.filter_by(role="viewer").first().id
        department_id = 1
        category_id = 1
    response = client.post(
        "/tickets/new",
        data={
            "title": "Access request",
            "description": "A valid test ticket description.",
            "requester_name": "Test Requester",
            "priority": "P3",
            "status": "New",
            "department_id": str(department_id),
            "category_id": str(category_id),
            "assignee_id": str(viewer_id),
        },
    )
    assert response.status_code == 400


def test_agent_cannot_assign_ticket_to_another_agent(client, app):
    with app.app_context():
        ticket_id = Ticket.query.first().id
        other_agent_id = User.query.filter_by(email="agent2@deskops.local").first().id
    login(client, "agent@deskops.local", "Agent@123")
    response = client.post(
        f"/tickets/{ticket_id}/update",
        data={"status": "In Progress", "priority": "P3", "assignee_id": str(other_agent_id)},
    )
    assert response.status_code == 403


def test_oversized_comment_is_not_saved(client, app):
    with app.app_context():
        ticket_id = Ticket.query.first().id
    login(client)
    response = client.post(
        f"/tickets/{ticket_id}/comment",
        data={"body": "x" * 5001},
        follow_redirects=False,
    )
    assert response.status_code == 302
    with app.app_context():
        ticket = db.session.get(Ticket, ticket_id)
        assert len(ticket.comments) == 0


def test_viewer_cannot_add_comments(client, app):
    with app.app_context():
        ticket_id = Ticket.query.first().id
    login(client, "viewer@deskops.local", "Viewer@123")
    response = client.post(
        f"/tickets/{ticket_id}/comment",
        data={"body": "This should be blocked for read-only viewers."},
    )
    assert response.status_code == 403
    with app.app_context():
        ticket = db.session.get(Ticket, ticket_id)
        assert len(ticket.comments) == 0
