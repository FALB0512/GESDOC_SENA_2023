import secrets
import time

from flask import (abort, current_app, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash

from . import bp
from .seguridad import iniciar_sesion, url_segura
from ..modelos import usuarios


@bp.before_app_request
def cargar_usuario():
    g.usuario = None
    usuario_id = session.get("usuario_id")
    if usuario_id is None:
        return

    usuario = usuarios.obtener(usuario_id)
    if usuario is None or not usuario["activo"]:
        session.clear()
        return

    limite = current_app.config["SESSION_LIFETIME_MINUTES"] * 60
    if time.time() - session.get("ultima_actividad", 0) > limite:
        session.clear()
        flash("Tu sesión se cerró por inactividad.")
        return

    session["ultima_actividad"] = time.time()
    g.usuario = usuario


@bp.before_app_request
def verificar_csrf():
    if request.method != "POST":
        return
    esperado = session.get("csrf", "")
    recibido = request.form.get("csrf_token", "")
    if not esperado or not secrets.compare_digest(recibido, esperado):
        abort(400)


@bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = usuarios.buscar_por_username(request.form.get("usuario", "").strip())
        clave = request.form.get("clave", "")
        if usuario and usuario["activo"] and check_password_hash(usuario["password_hash"], clave):
            iniciar_sesion(usuario["id"])
            return redirect(url_segura(request.args.get("siguiente")))
        error = "Usuario o contraseña incorrectos."
    return render_template("login.html", error=error)


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
