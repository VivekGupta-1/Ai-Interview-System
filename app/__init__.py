import os
from dotenv import load_dotenv
from flask import Flask
from .models.db import db
from .routes.auth import auth_bp
from .routes.candidate import candidate_bp
from .routes.admin import admin_bp

load_dotenv()


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # ── Config ──────────────────────────────────────────────────────────────── #
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-in-prod")
    db_url = os.environ.get("DATABASE_URL", "sqlite:///interview.db")
    # Render/Neon: postgres:// → postgresql://
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }

    # ── Extensions ───────────────────────────────────────────────────────────── #
    db.init_app(app)

    # ── Blueprints ───────────────────────────────────────────────────────────── #
    app.register_blueprint(auth_bp)
    app.register_blueprint(candidate_bp)
    app.register_blueprint(admin_bp)

    # ── Template filters ─────────────────────────────────────────────────────── #
    @app.template_filter("fmtdate")
    def fmtdate(value):
        if not value:
            return "—"
        try:
            from datetime import datetime
            if isinstance(value, str):
                value = datetime.fromisoformat(value.replace("Z", ""))
            return value.strftime("%d %b %Y, %H:%M")
        except Exception:
            return str(value)

    @app.template_filter("grade")
    def grade(pct):
        if pct >= 85:
            return "A+"
        elif pct >= 75:
            return "A"
        elif pct >= 65:
            return "B+"
        elif pct >= 55:
            return "B"
        elif pct >= 45:
            return "C"
        else:
            return "F"

    # ── DB init + seed ───────────────────────────────────────────────────────── #
    with app.app_context():
        db.create_all()
        from .services.seed import seed_data
        seed_data()

    return app
