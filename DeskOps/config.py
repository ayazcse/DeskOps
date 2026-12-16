import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-development-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///deskops.db").replace("postgres://", "postgresql+psycopg://", 1).replace("postgresql://", "postgresql+psycopg://", 1) if os.getenv("DATABASE_URL", "").startswith(("postgres://", "postgresql://")) else os.getenv("DATABASE_URL", "sqlite:///deskops.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    WTF_CSRF_TIME_LIMIT = None
    DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
    TIMEZONE = os.getenv("TIMEZONE", "Asia/Kolkata")
