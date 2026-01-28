import os
from pathlib import Path

from flask import Flask

from models import db


def create_app() -> Flask:
    """
    App factory for clean structure (student-friendly).
    """

    app = Flask(__name__)

    # Basic session security (for college projects this is fine).
    # In production, keep SECRET_KEY in environment variables.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # SQLite DB (database.db in project root)
    base_dir = Path(__file__).resolve().parent
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{base_dir / 'database.db'}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Uploads for profile pictures go inside /static/uploads
    upload_dir = base_dir / "static" / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    app.config["UPLOAD_FOLDER"] = str(upload_dir)
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB max upload

    db.init_app(app)

    # Blueprints (import here to avoid circular imports)
    from routes.auth import auth_bp
    from routes.profile import profile_bp
    from routes.post import post_bp
    from routes.connection import connection_bp
    from routes.search import search_bp
    from routes.notification import notification_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(post_bp)
    app.register_blueprint(connection_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(notification_bp)

    @app.cli.command("init-db")
    def init_db_command():
        """Initialize the database tables."""
        with app.app_context():
            db.create_all()
        print("Database initialized (tables created).")

    return app


app = create_app()

if __name__ == "__main__":
    # Debug=True for development only (college project).
    app.run(host="0.0.0.0", port=8000,debug=True)

