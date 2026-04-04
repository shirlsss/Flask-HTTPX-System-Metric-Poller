""" Application Factory"""

from flask import Flask
from monitor import Monitor

def create_app():
    app = Flask(__name__)

    app.config["monitor"] = Monitor()

    from .api.routes import api_bp

    app.register_blueprint(api_bp)

    return app