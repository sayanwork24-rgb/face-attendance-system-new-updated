
import os

from flask import Flask

from config import Config

from app.auth import auth_bp
from app.dashboard_routes import dashboard_bp
from app.student_routes import student_bp
from app.attendance_routes import attendance_bp
from app.camera_routes import camera_bp


# Project root directory
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)


def create_app():

    app = Flask(
        __name__,
        template_folder=os.path.join(BASE_DIR, "templates"),
        static_folder=os.path.join(BASE_DIR, "static")
    )

    app.config.from_object(Config)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(camera_bp)

    return app
