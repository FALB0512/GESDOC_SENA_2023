from flask import Flask

from . import auth, db
from .auth import bp as auth_bp
from .config import Config
from .routes import bp
from .vistas import admin_bp, documentos_bp


def create_app(config_extra=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_extra:
        app.config.update(config_extra)

    app.teardown_appcontext(db.close_db)
    app.cli.add_command(db.init_db_command)
    app.register_blueprint(bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(documentos_bp)
    app.register_blueprint(admin_bp)
    auth.init_app(app)
    return app
