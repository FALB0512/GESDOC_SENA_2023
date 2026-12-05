import secrets
import time

from flask import (abort, current_app, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash

from . import bp
from .seguridad import iniciar_sesion, login_requerido, url_segura
from ..modelos import usuarios
from ..validaciones import Validador

ENDPOINTS_SIN_CAMBIO = ("auth.cambiar_clave", "auth.logout", "static")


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


@bp.before_app_request
def exigir_cambio_clave():
    if g.usuario is None or not g.usuario["debe_cambiar_clave"]:
        return None
    if request.endpoint in ENDPOINTS_SIN_CAMBIO or request.endpoint is None:
        return None
    flash("Debe cambiar su contraseña antes de continuar.", "warning")
    return redirect(url_for("auth.cambiar_clave"))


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


@bp.route("/cambiar-clave", methods=["GET", "POST"])
@login_requerido
def cambiar_clave():
    errores, valores = {}, {}
    if request.method == "POST":
        actual = request.form.get("clave_actual", "")
        nueva = request.form.get("clave_nueva", "")
        confirmar = request.form.get("clave_confirmar", "")
        v = Validador()
        if not check_password_hash(g.usuario["password_hash"], actual):
            v.error("clave_actual", "La contraseña actual no es correcta.")
        nueva = v.clave("clave_nueva", nueva, g.usuario["username"])
        if nueva and nueva == actual:
            v.error("clave_nueva", "La nueva contraseña debe ser distinta de la actual.")
        if nueva and nueva != confirmar:
            v.error("clave_confirmar", "Las contraseñas no coinciden.")
        if not v.errores:
            usuarios.cambiar_clave(g.usuario["id"], nueva)
            flash("Contraseña actualizada.", "success")
            return redirect(url_for("principal.inicio"))
        errores = v.errores
    return render_template("cambiar_clave.html", titulo="Cambiar contraseña",
                           errores=errores, obligatorio=g.usuario["debe_cambiar_clave"])


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
