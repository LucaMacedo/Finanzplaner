import os
import secrets
from pathlib import Path

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

from .config import Config


db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'main.login'


def create_app(test_config=None):
    package_dir = Path(__file__).resolve().parent
    project_dir = package_dir.parent
    app = Flask(
        __name__,
        template_folder=str(project_dir / 'templates'),
        static_folder=str(project_dir / 'static'),
    )
    app.config.from_object(Config)
    app.config.update(
        SECRET_KEY=os.getenv('FINANZPLANER_SECRET_KEY') or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI='sqlite:///' + os.getenv(
            'FINANZPLANER_DB_PATH',
            str(project_dir / 'finanzplaner.db'),
        ),
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    login_manager.init_app(app)

    from .models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from .routes import main_bp

    app.register_blueprint(main_bp)
    return app
