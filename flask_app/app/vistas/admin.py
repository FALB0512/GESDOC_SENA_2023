import sqlite3

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..auth.seguridad import admin_requerido
from ..modelos import catalogos, usuarios

bp = Blueprint("admin", __name__, url_prefix="/admin")

TABLAS = {"ciudad": "Ciudades", "dependencia": "Dependencias", "tipo_documento": "Tipos de documento"}


@bp.route("/catalogos/<tabla>", methods=["GET", "POST"])
@admin_requerido
def catalogo(tabla):
    if tabla not in TABLAS:
        abort(404)
    if request.method == "POST":
        try:
            catalogos.crear(tabla, request.form.get("nombre"))
            flash("Registro agregado.", "success")
        except ValueError as error:
            flash(str(error), "danger")
        return redirect(url_for("admin.catalogo", tabla=tabla))
    return render_template("catalogos.html", titulo=TABLAS[tabla], tabla=tabla,
                           menu=TABLAS, filas=catalogos.listar(tabla))


@bp.route("/usuarios", methods=["GET", "POST"])
@admin_requerido
def gestion_usuarios():
    if request.method == "POST":
        try:
            usuarios.crear(
                request.form.get("username"),
                request.form.get("clave", ""),
                nombre=request.form.get("nombre", "").strip(),
                apellido=request.form.get("apellido", "").strip(),
                correo=request.form.get("correo", "").strip(),
                perfil=request.form.get("perfil", usuarios.RADICADOR),
            )
            flash("Usuario creado.", "success")
        except sqlite3.IntegrityError:
            flash("Ese nombre de usuario ya existe.", "danger")
        except ValueError as error:
            flash(str(error), "danger")
        return redirect(url_for("admin.gestion_usuarios"))
    return render_template("usuarios.html", titulo="Usuarios", filas=usuarios.listar_todos())
