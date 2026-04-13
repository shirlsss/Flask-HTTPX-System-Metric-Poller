from .config import DATABASE_PATH
from .models import ServerRecord, MetricsSnapshot
from .database import db
from flask import Flask
from pathlib import Path

def create_app(db_path=None):
    """Application Factory"""
    app = Flask(__name__)

    db_path = Path(config.DATABASE_PATH)

    db_path.parent.mkdir(exist_ok=True)
    db.init(db_path or DATABASE_PATH)
    

    @app.before_request
    def before_request():
        db.connect(reuse_if_open=True)

    @app.teardown_appcontext
    def teardown(exc):
        if not db.is_closed():
            db.close()

    from .api import api_bp
    app.register_blueprint(api_bp)
    db.connect(reuse_if_open=True)
    # db.drop_tables([ServerRecord, MetricsSnapshot], safe=True)
    db.create_tables([ServerRecord, MetricsSnapshot], safe=True)
    db.close()

    return app


