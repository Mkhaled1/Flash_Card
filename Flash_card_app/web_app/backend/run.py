import os
from pathlib import Path

from flask import Flask
from sqlalchemy import inspect, text
from app.config import Config
from app.models import db
from app.routes import api


PUBLIC_DIR = Path(__file__).resolve().parents[3] / "public"


def create_app():
    """Application factory"""
    app = Flask(
        __name__,
        static_folder=str(PUBLIC_DIR),
        static_url_path="",
    )
    app.config.from_object(Config)
    
    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite:"):
        Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    @app.route("/")
    def index():
        return app.send_static_file("index.html")

    # Initialize database
    db.init_app(app)
    
    # Register blueprints
    app.register_blueprint(api)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        deck_columns = {
            column['name'] for column in inspect(db.engine).get_columns('decks')
        }
        if 'is_archived' not in deck_columns:
            db.session.execute(text(
                'ALTER TABLE decks ADD COLUMN is_archived BOOLEAN NOT NULL DEFAULT FALSE'
            ))
            db.session.commit()
        if 'folder_id' not in deck_columns:
            db.session.execute(text(
                'ALTER TABLE decks ADD COLUMN folder_id INTEGER REFERENCES folders(id)'
            ))
            db.session.commit()
    
    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        debug=False,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
    )
