from flask import Blueprint

from .seguridad import token_csrf

bp = Blueprint("auth", __name__)

# Registra las rutas y los hooks sobre bp
from . import rutas  # noqa: E402,F401


def init_app(app):
    from .cli import crear_admin

    app.cli.add_command(crear_admin)
    app.jinja_env.globals["csrf_token"] = token_csrf
