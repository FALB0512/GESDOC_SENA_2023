from flask import Blueprint, jsonify, render_template

from .auth.seguridad import login_requerido
from .db import get_db

bp = Blueprint("principal", __name__)


@bp.get("/")
@login_requerido
def inicio():
    return render_template("inicio.html")


@bp.get("/salud")
def salud():
    get_db().execute("SELECT 1").fetchone()
    return jsonify(estado="ok", base_datos="conectada")
