from flask import Blueprint, abort, flash, g, redirect, render_template, request, send_file, url_for

from ..archivo import generar_archivo_anual
from ..auth.seguridad import admin_requerido
from ..modelos import catalogos, documentos as D, usuarios
from ..paginacion import paginar
from ..validaciones import Validador

bp = Blueprint("admin", __name__, url_prefix="/admin")

TABLAS = {"ciudad": "Ciudades", "dependencia": "Dependencias", "tipo_documento": "Tipos de documento"}


def _id_formulario():
    registro_id = request.form.get("id", type=int)
    if registro_id is None:
        abort(400)
    return registro_id


def _edicion(editar_id, errores, valores):
    """Reabre el modal de edición del registro con los valores y errores enviados."""
    if editar_id is None or not errores:
        return None
    return {"id": editar_id, "errores": errores, "valores": valores}


@bp.route("/catalogos/<tabla>", methods=["GET", "POST"])
@admin_requerido
def catalogo(tabla):
    if tabla not in TABLAS:
        abort(404)
    errores, valores, editar_id = {}, {}, None
    if request.method == "POST":
        accion = request.form.get("accion", "crear")
        if accion == "eliminar":
            return _eliminar_catalogo(tabla, _id_formulario())
        if accion == "editar":
            editar_id = _id_formulario()
            if catalogos.obtener(tabla, editar_id) is None:
                abort(404)
        v = Validador()
        nombre = v.texto("nombre", request.form.get("nombre"), minimo=2, maximo=100)
        if nombre and not v.errores and catalogos.existe(tabla, nombre, excepto_id=editar_id or 0):
            v.error("nombre", "Ya existe un registro con ese nombre.")
        if not v.errores:
            if editar_id is None:
                catalogos.crear(tabla, nombre)
                flash("Registro agregado.", "success")
            else:
                catalogos.actualizar(tabla, editar_id, nombre)
                flash("Registro actualizado.", "success")
            return redirect(url_for("admin.catalogo", tabla=tabla))
        errores, valores = v.errores, request.form
    filas, pag = paginar(catalogos.listar(tabla))
    return render_template("catalogos.html", titulo=TABLAS[tabla], tabla=tabla, menu=TABLAS,
                           filas=filas, pag=pag, errores=errores, valores=valores,
                           abrir_modal=bool(errores) and editar_id is None,
                           edicion=_edicion(editar_id, errores, valores))


def _eliminar_catalogo(tabla, registro_id):
    registro = catalogos.obtener(tabla, registro_id)
    if registro is None:
        abort(404)
    usos = catalogos.en_uso(tabla, registro_id)
    if usos:
        flash(f"No se puede eliminar «{registro['nombre']}»: está asignado a {usos} documento(s).", "danger")
    else:
        catalogos.eliminar(tabla, registro_id)
        flash("Registro eliminado.", "success")
    return redirect(url_for("admin.catalogo", tabla=tabla))


@bp.route("/usuarios", methods=["GET", "POST"])
@admin_requerido
def gestion_usuarios():
    errores, valores, editar_id = {}, {}, None
    if request.method == "POST":
        accion = request.form.get("accion", "crear")
        if accion in ("activar", "inactivar", "eliminar"):
            return _accion_usuario(accion, _id_formulario())
        objetivo = None
        if accion == "editar":
            editar_id = _id_formulario()
            objetivo = usuarios.obtener(editar_id)
            if objetivo is None:
                abort(404)
        v = Validador()
        if objetivo is None:
            usuario = v.usuario("username", request.form.get("username"))
        else:
            usuario = objetivo["username"]
        nombre = v.texto("nombre", request.form.get("nombre"), requerido=False, maximo=100)
        apellido = v.texto("apellido", request.form.get("apellido"), requerido=False, maximo=100)
        correo = v.correo("correo", request.form.get("correo"), requerido=False)
        perfil = v.opcion("perfil", request.form.get("perfil"), usuarios.PERFILES)
        if objetivo is None:
            clave = v.clave("clave", request.form.get("clave"), usuario)
            if usuario and not v.errores and usuarios.buscar_por_username(usuario):
                v.error("username", "Ese nombre de usuario ya existe.")
        else:
            clave = request.form.get("clave") or None
            if clave:
                clave = v.clave("clave", clave, usuario)
            if perfil and perfil != objetivo["perfil"]:
                _validar_cambio_perfil(objetivo, v)
        if not v.errores:
            if objetivo is None:
                usuarios.crear(usuario, clave, nombre=nombre or "", apellido=apellido or "",
                               correo=correo or "", perfil=perfil, debe_cambiar_clave=1)
                flash("Usuario creado.", "success")
            else:
                usuarios.actualizar(editar_id, nombre=nombre or "", apellido=apellido or "",
                                    correo=correo or "", perfil=perfil, clave=clave)
                flash("Usuario actualizado.", "success")
            return redirect(url_for("admin.gestion_usuarios"))
        errores, valores = v.errores, request.form
    filas, pag = paginar(usuarios.listar_todos())
    return render_template("usuarios.html", titulo="Usuarios", filas=filas, pag=pag,
                           errores=errores, valores=valores, abrir_modal=bool(errores) and editar_id is None,
                           edicion=_edicion(editar_id, errores, valores), yo=g.usuario["id"])


@bp.get("/archivo")
@admin_requerido
def archivo_anual():
    return render_template("archivo.html", titulo="Archivo anual", anios=D.anios_disponibles())


@bp.get("/archivo/<int:anio>")
@admin_requerido
def descargar_archivo(anio):
    if not 2000 <= anio <= 2100 or anio not in D.anios_disponibles():
        abort(404)
    return send_file(generar_archivo_anual(anio), mimetype="application/zip", as_attachment=True,
                     download_name=f"archivo_gesdoc_{anio}.zip")


def _es_ultimo_admin(usuario):
    return (usuario["perfil"] == usuarios.ADMINISTRADOR and bool(usuario["activo"])
            and usuarios.administradores_activos() <= 1)


def _validar_cambio_perfil(objetivo, v):
    if objetivo["id"] == g.usuario["id"] and objetivo["perfil"] == usuarios.ADMINISTRADOR:
        v.error("perfil", "No puede quitarse a sí mismo el perfil de administrador.")
    elif _es_ultimo_admin(objetivo):
        v.error("perfil", "Debe quedar al menos un administrador activo.")


def _accion_usuario(accion, usuario_id):
    objetivo = usuarios.obtener(usuario_id)
    if objetivo is None:
        abort(404)
    if objetivo["id"] == g.usuario["id"]:
        flash("No puede inactivar ni eliminar su propio usuario.", "danger")
    elif accion == "eliminar":
        movimientos = usuarios.movimientos_asociados(usuario_id)
        if movimientos:
            flash(f"No se puede eliminar a «{objetivo['username']}»: tiene {movimientos} documento(s) "
                  "o movimiento(s) asociados. Puede inactivarlo.", "danger")
        elif _es_ultimo_admin(objetivo):
            flash("Debe quedar al menos un administrador activo.", "danger")
        else:
            usuarios.eliminar(usuario_id)
            flash("Usuario eliminado.", "success")
    elif accion == "inactivar" and _es_ultimo_admin(objetivo):
        flash("Debe quedar al menos un administrador activo.", "danger")
    else:
        activo = accion == "activar"
        usuarios.cambiar_activo(usuario_id, activo)
        flash("Usuario activado." if activo else "Usuario inactivado.", "success")
    return redirect(url_for("admin.gestion_usuarios"))
