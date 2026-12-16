from datetime import datetime, timedelta
from app.extensions import db
from app.models import Ticket, User, Department, Category
from app.services.sla import snapshot
from .conftest import login


def test_healthz(client):
    response = client.get('/healthz')
    assert response.status_code == 200
    assert response.json['status'] == 'ok'


def test_login_and_dashboard(client):
    response = login(client)
    assert response.status_code == 200
    assert b'SERVICE DESK OVERVIEW' in response.data


def test_ticket_create_and_detail(client, app):
    login(client)
    with app.app_context():
        dept = Department.query.first(); cat = Category.query.first()
        dept_id, cat_id = dept.id, cat.id
    response = client.post('/tickets/new', data={
        'title':'Wi-Fi access issue','description':'User cannot connect to the internal wireless network.',
        'requester_name':'Demo User','priority':'P2','status':'New',
        'department_id':str(dept_id),'category_id':str(cat_id)
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Wi-Fi access issue' in response.data


def test_viewer_cannot_create_ticket(client):
    login(client, 'viewer@deskops.local', 'Viewer@123')
    response = client.get('/tickets/new')
    assert response.status_code == 403


def test_sla_pause_clock(app):
    with app.app_context():
        t = Ticket.query.first()
        t.created_at = datetime.utcnow() - timedelta(hours=1)
        t.sla_paused_minutes_total = 30
        s = snapshot(t)
        assert s['active_elapsed'] < 40
        t.sla_paused_at = datetime.utcnow() - timedelta(minutes=30)
        s2 = snapshot(t)
        assert s2['active_elapsed'] < s['active_elapsed']


def test_excel_export(client):
    login(client, 'viewer@deskops.local', 'Viewer@123')
    response = client.get('/reports/export.xlsx')
    assert response.status_code == 200
    assert response.mimetype == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    assert response.data[:2] == b'PK'
