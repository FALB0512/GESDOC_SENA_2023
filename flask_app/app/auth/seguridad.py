import secrets
import time
from functools import wraps

from flask import abort, g, redirect, request, session, url_for


def token_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def iniciar_sesion(usuario_id):
    session.clear()
    session["usuario_id"] = usuario_id
    session["ultima_actividad"] = time.time()
    token_csrf()


def url_segura(destino):
    """Evita redirecciones a sitios externos (open redirect)."""
    if destino and destino.startswith("/") and not destino.startswith("//"):
        return destino
    return url_for("principal.inicio")


def login_requerido(vista):
    @wraps(vista)
    def envoltorio(*args, **kwargs):
        if g.get("usuario") is None:
            return redirect(url_for("auth.login", siguiente=request.path))
        return vista(*args, **kwargs)

    return envoltorio


def perfil_requerido(*perfiles):
    """Permite la vista solo a los perfiles indicados; el resto recibe 403."""

    def decorador(vista):
        @wraps(vista)
        def envoltorio(*args, **kwargs):
            if g.get("usuario") is None:
                return redirect(url_for("auth.login", siguiente=request.path))
            if g.usuario["perfil"] not in perfiles:
                abort(403)
            return vista(*args, **kwargs)

        return envoltorio

    return decorador


def admin_requerido(vista):
    return perfil_requerido("administrador")(vista)
