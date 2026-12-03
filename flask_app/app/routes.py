from flask import Blueprint, g, jsonify, render_template

from .auth.seguridad import login_requerido
from .db import get_db
from .modelos import estadisticas

bp = Blueprint("principal", __name__)


@bp.get("/")
@login_requerido
def inicio():
    datos = estadisticas.panel(g.usuario)
    return render_template("inicio.html", d=datos)


@bp.get("/salud")
def salud():
    get_db().execute("SELECT 1").fetchone()
    return jsonify(estado="ok", base_datos="conectada")
