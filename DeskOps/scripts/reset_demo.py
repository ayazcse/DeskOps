from app import create_app
from app.extensions import db
from app.seed import seed_demo_data

app = create_app({"DEMO_MODE": False})
with app.app_context():
    db.drop_all()
    db.create_all()
    print(seed_demo_data(force=True))
