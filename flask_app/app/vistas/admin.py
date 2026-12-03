from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..auth.seguridad import admin_requerido
from ..modelos import catalogos, usuarios
from ..validaciones import Validador

bp = Blueprint("admin", __name__, url_prefix="/admin")

TABLAS = {"ciudad": "Ciudades", "dependencia": "Dependencias", "tipo_documento": "Tipos de documento"}


@bp.route("/catalogos/<tabla>", methods=["GET", "POST"])
@admin_requerido
def catalogo(tabla):
    if tabla not in TABLAS:
        abort(404)
    errores, valores = {}, {}
    if request.method == "POST":
        v = Validador()
        nombre = v.texto("nombre", request.form.get("nombre"), minimo=2, maximo=100)
        if nombre and not v.errores and catalogos.existe(tabla, nombre):
            v.error("nombre", "Ya existe un registro con ese nombre.")
        if not v.errores:
            catalogos.crear(tabla, nombre)
            flash("Registro agregado.", "success")
            return redirect(url_for("admin.catalogo", tabla=tabla))
        errores, valores = v.errores, request.form
    return render_template("catalogos.html", titulo=TABLAS[tabla], tabla=tabla, menu=TABLAS,
                           filas=catalogos.listar(tabla), errores=errores, valores=valores,
                           abrir_modal=bool(errores))


@bp.route("/usuarios", methods=["GET", "POST"])
@admin_requerido
def gestion_usuarios():
    errores, valores = {}, {}
    if request.method == "POST":
        v = Validador()
        usuario = v.usuario("username", request.form.get("username"))
        clave = v.clave("clave", request.form.get("clave"), usuario)
        nombre = v.texto("nombre", request.form.get("nombre"), requerido=False, maximo=100)
        apellido = v.texto("apellido", request.form.get("apellido"), requerido=False, maximo=100)
        correo = v.correo("correo", request.form.get("correo"), requerido=False)
        perfil = v.opcion("perfil", request.form.get("perfil"), usuarios.PERFILES)
        if usuario and not v.errores and usuarios.buscar_por_username(usuario):
            v.error("username", "Ese nombre de usuario ya existe.")
        if not v.errores:
            usuarios.crear(usuario, clave, nombre=nombre or "", apellido=apellido or "",
                           correo=correo or "", perfil=perfil)
            flash("Usuario creado.", "success")
            return redirect(url_for("admin.gestion_usuarios"))
        errores, valores = v.errores, request.form
    return render_template("usuarios.html", titulo="Usuarios", filas=usuarios.listar_todos(),
                           errores=errores, valores=valores, abrir_modal=bool(errores))
