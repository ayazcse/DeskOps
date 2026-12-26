from flask import Flask, redirect, url_for
import os
from config import Config
from .extensions import db, login_manager, csrf, migrate
from werkzeug.middleware.proxy_fix import ProxyFix


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    if app.config.get("APP_ENV") == "production" and not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY must be configured in production.")
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app); login_manager.init_app(app); csrf.init_app(app); migrate.init_app(app, db)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"
    from .routes import main_bp, auth_bp, ticket_bp, report_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(ticket_bp, url_prefix="/tickets")
    app.register_blueprint(report_bp, url_prefix="/reports")
    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if app.config.get("APP_ENV") == "production":
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
        return response
    @app.get("/healthz")
    def healthz(): return {"status": "ok", "service": "DeskOps"}, 200
    @app.cli.command("seed-demo")
    def seed_command():
        from .seed import seed_demo_data
        db.create_all(); print(seed_demo_data())
    @app.cli.command("reset-demo")
    def reset_command():
        from .seed import seed_demo_data
        db.drop_all(); db.create_all(); print(seed_demo_data(force=True))
    with app.app_context():
        db.create_all()
        from .seed import seed_demo_data
        if app.config.get("DEMO_MODE", True): seed_demo_data()
    return app
