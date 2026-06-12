from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__, 
        static_folder=os.path.abspath("static"),  # ← absolute path fix
        template_folder="templates"
    )
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from app.routes.auth import auth
    from app.routes.events import events
    app.register_blueprint(auth)
    app.register_blueprint(events)

    with app.app_context():
        db.create_all()

    return app