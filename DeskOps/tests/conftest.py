import pytest
from app import create_app
from app.extensions import db
from app.seed import seed_demo_data

@pytest.fixture()
def app():
    app = create_app({
        "TESTING": True,
        "APP_ENV": "testing",
        "TRUSTED_HOSTS": None,
        "SESSION_COOKIE_SECURE": False,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
        "DEMO_MODE": False,
        "SECRET_KEY": "test-secret-key-not-for-production",
    })
    with app.app_context():
        db.drop_all(); db.create_all(); seed_demo_data()
    yield app
    with app.app_context(): db.session.remove(); db.drop_all()

@pytest.fixture()
def client(app): return app.test_client()

def login(client, email="admin@deskops.local", password="DeskOps@123"):
    return client.post("/auth/login", data={"email": email, "password": password}, follow_redirects=True)
