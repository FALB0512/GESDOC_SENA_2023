from flask import Blueprint, jsonify

from .db import get_db

bp = Blueprint("principal", __name__)


@bp.get("/salud")
def salud():
    get_db().execute("SELECT 1").fetchone()
    return jsonify(estado="ok", base_datos="conectada")
