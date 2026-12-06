from flask import (Blueprint, abort, current_app, flash, g, jsonify, redirect, render_template,
                   request, send_from_directory, session, url_for)

from ..archivos import guardar_pdf, validar_pdf
from ..paginacion import paginar
from ..qr import imagen_qr
from ..validaciones import MAXIMO_ID, ErrorValidacion, Validador
from ..auth.seguridad import login_requerido, perfil_requerido
from ..modelos import catalogos, documentos as D, usuarios

bp = Blueprint("documentos", __name__, url_prefix="/documentos")

TITULOS = {"recibido": "Documentos recibidos", "enviado": "Documentos enviados",
           "otros": "Otros recibidos"}
TITULOS_SINGULAR = {"recibido": "documento recibido", "enviado": "documento enviado",
                    "otros": "otro recibido"}
COLUMNAS = {
    "recibido": ["numero_radicado", "fecha_recibido", "nombre_entidad_persona", "asunto", "prioridad"],
    "enviado": ["numero_radicado", "fecha_radicacion", "nombre_destinatario", "asunto"],
    "otros": ["numero_radicado", "fecha_recibido", "nombre_remitente", "radicado_origen", "prioridad"],
}
FECHA = {"recibido": "fecha_recibido", "enviado": "fecha_radicacion", "otros": "fecha_recibido"}
ETIQUETAS = {
    "numero_radicado": "Radicado", "fecha_recibido": "Fecha de recibido",
    "fecha_radicacion": "Fecha de radicación", "nombre_entidad_persona": "Entidad o persona",
    "asunto": "Asunto", "nombre_destinatario": "Destinatario", "nombre_remitente": "Remitente",
    "radicado_origen": "Radicado de origen", "prioridad": "Prioridad",
}
PRIORIDADES = [("Alta", "Alta"), ("Media", "Media"), ("Baja", "Baja")]
OPCIONALES = {"observaciones"}

# (campo, etiqueta, tipo de control). Los catálogos usan 'catalogo:<tabla>'.
CAMPOS = {
    "recibido": [
        ("nombre_entidad_persona", "Entidad o persona", "texto"),
        ("asunto", "Asunto", "texto"),
        ("radicado_origen", "Radicado de origen", "texto"),
        ("contenido", "Contenido", "area"),
        ("fecha_creacion_documento", "Fecha del documento", "fecha"),
        ("anexos", "Anexos", "numero"),
        ("tipo_documento_id", "Tipo de documento", "catalogo:tipo_documento"),
        ("ciudad_id", "Ciudad", "catalogo:ciudad"),
        ("dependencia_id", "Dependencia", "catalogo:dependencia"),
        ("destinatario_id", "Funcionario asignado", "usuario"),
        ("prioridad", "Prioridad", "prioridad"),
        ("correo_destinatario", "Correo del funcionario", "correo"),
        ("archivo_pdf", "Archivo PDF", "pdf"),
        ("observaciones", "Observaciones", "area"),
    ],
    "enviado": [
        ("dependencia_id", "Dependencia", "catalogo:dependencia"),
        ("asunto", "Asunto", "texto"),
        ("anexos", "Anexos", "numero"),
        ("nombre_destinatario", "Destinatario", "texto"),
        ("ciudad_id", "Ciudad", "catalogo:ciudad"),
        ("tipo_documento_id", "Tipo de documento", "catalogo:tipo_documento"),
        ("archivo_pdf", "Archivo PDF", "pdf"),
        ("observaciones", "Observaciones", "area"),
    ],
    "otros": [
        ("nombre_remitente", "Remitente", "texto"),
        ("funcionario_destino_id", "Funcionario destino", "usuario"),
        ("radicado_origen", "Radicado de origen", "texto"),
        ("tipo_documento_id", "Tipo de documento", "catalogo:tipo_documento"),
        ("prioridad", "Prioridad", "prioridad"),
        ("ciudad_id", "Ciudad", "catalogo:ciudad"),
        ("anexos", "Anexos", "numero"),
        ("dependencia_id", "Dependencia", "catalogo:dependencia"),
        ("archivo_pdf", "Archivo PDF", "pdf"),
        ("correo_destinatario", "Correo del funcionario", "correo"),
    ],
}


def _tipo_valido(tipo):
    if tipo not in D.DOCUMENTOS:
        abort(404)


def _opciones(tipo_control):
    if tipo_control.startswith("catalogo:"):
        return [(f["id"], f["nombre"]) for f in catalogos.listar(tipo_control.split(":")[1])]
    if tipo_control == "usuario":
        return [(u["id"], f"{u['nombre']} {u['apellido']} ({u['username']})".replace("  ", " ").strip())
                for u in usuarios.listar_activos()]
    if tipo_control == "prioridad":
        return PRIORIDADES
    return []


def _campos_formulario(tipo):
    return [
        {"name": nombre, "label": etiqueta, "kind": control,
         "required": nombre not in OPCIONALES, "options": _opciones(control)}
        for nombre, etiqueta, control in CAMPOS[tipo]
    ]


def _leer_formulario(tipo, con_llegado=False):
    """Lee y valida el formulario. Lanza ErrorValidacion con un mensaje por campo."""
    v = Validador()
    datos = {}
    for nombre, _etiqueta, control in CAMPOS[tipo]:
        if control == "pdf":
            continue
        requerido = nombre not in OPCIONALES
        valor = request.form.get(nombre, "")
        if control == "numero":
            datos[nombre] = v.entero(nombre, valor, requerido)
        elif control == "usuario" or control.startswith("catalogo:"):
            datos[nombre] = v.entero(nombre, valor, requerido, maximo=MAXIMO_ID)
        elif control == "fecha":
            datos[nombre] = v.fecha(nombre, valor, requerido)
        elif control == "prioridad":
            datos[nombre] = v.opcion(nombre, valor, [p[0] for p in PRIORIDADES], requerido)
        elif control == "correo":
            datos[nombre] = v.correo(nombre, valor, requerido)
        elif control == "area":
            datos[nombre] = v.texto(nombre, valor, requerido, maximo=2000)
        else:
            datos[nombre] = v.texto(nombre, valor, requerido, maximo=255)
    if con_llegado:
        datos["radicado_respuesta"] = v.radicado("radicado_respuesta", request.form.get("radicado_respuesta"))
    try:
        validar_pdf(request.files.get("archivo_pdf"))
    except ValueError as error:
        v.error("archivo_pdf", str(error))
    v.ok()
    # El PDF se guarda solo cuando todo lo demás es válido, para no dejar archivos huérfanos
    datos["archivo_pdf"] = guardar_pdf(request.files.get("archivo_pdf"))
    return datos


def _observacion():
    v = Validador()
    texto = v.texto("observacion", request.form.get("observacion"), requerido=False, maximo=500)
    v.ok()
    return texto


def _nombre_usuario(usuario_id):
    u = usuarios.obtener(usuario_id) if usuario_id else None
    if u is None:
        return "—"
    return f"{u['nombre']} {u['apellido']}".strip() or u["username"]


def _filas_detalle(tipo, doc):
    filas = [("Radicado", doc["numero_radicado"]), ("Fecha de registro", doc[FECHA[tipo]])]
    if tipo in ("recibido", "otros"):
        filas.append(("Estado", "Archivado" if doc["archivado"] else "Activo"))
        filas.append(("Gestión", D.GESTIONES.get(doc["gestion"], "Sin gestionar")))
        filas.append(("Radicado por", _nombre_usuario(doc["radicado_por_id"])))
    for nombre, etiqueta, control in CAMPOS[tipo]:
        if control == "pdf":
            continue
        valor = doc[nombre]
        if control == "usuario" and valor is not None:
            u = usuarios.obtener(valor)
            valor = f"{u['nombre']} {u['apellido']}".strip() or u["username"] if u else valor
        elif control.startswith("catalogo:") and valor is not None:
            valor = dict(_opciones(control)).get(valor, valor)
        filas.append((etiqueta, valor))
    return filas


TIPO_SIGLA = {"recibido": ("RE", "Recibido"), "enviado": ("EN", "Enviado"), "otros": ("OR", "Otro recibido")}
ACCIONES_TEXTO = {"revision": "Marcado para revisión", "informativo": "Marcado como informativo",
                  "respuesta": "Marcado para respuesta", "traslado": "Trasladado", "finalizado": "Finalizado"}


@bp.get("/")
@login_requerido
def general():
    texto = (request.args.get("q") or "").strip()[:100]
    tipo = request.args.get("tipo", "todos")
    estado = request.args.get("estado", "todos")
    anio = request.args.get("anio", "")
    if tipo not in ("todos", *D.DOCUMENTOS) or estado not in ("todos", "activos", "archivados"):
        abort(400)
    if anio and not (anio.isdigit() and len(anio) == 4):
        abort(400)
    filas, pag = paginar(D.buscar_general(g.usuario, texto, tipo, estado, anio=anio or None))
    contexto = dict(filas=filas, pag=pag, texto=texto, tipo=tipo, estado=estado, anio=anio,
                    anios=D.anios_disponibles(), siglas=TIPO_SIGLA)
    if request.args.get("parcial"):
        return render_template("_documentos_tabla.html", **contexto)
    return render_template("documentos.html", titulo="Documentos", **contexto)


def _trazabilidad(tipo, doc, historial, respuesta, llegado):
    """Eventos del documento en orden cronológico: radicación, gestiones y respuestas."""
    quien = doc["radicado_por_id"] if tipo in ("recibido", "otros") else doc["remitente_id"]
    eventos = [{"fecha": doc[FECHA[tipo]], "titulo": "Radicado", "actor": _nombre_usuario(quien),
                "destino": None, "observacion": None}]
    for m in reversed(historial):
        eventos.append({
            "fecha": m["fecha"], "titulo": ACCIONES_TEXTO.get(m["accion"], m["accion"]),
            "actor": f"{m['actor_nombre'] or m['actor']} {m['actor_apellido'] or ''}".strip(),
            "destino": (f"{m['destino_nombre'] or m['destino']} {m['destino_apellido'] or ''}".strip()
                        if m["destino"] else None),
            "observacion": m["observacion"]})
    if respuesta is not None:
        eventos.append({"fecha": respuesta["fecha_radicacion"],
                        "titulo": f"Respondido con {respuesta['numero_radicado']}",
                        "actor": _nombre_usuario(respuesta["remitente_id"]), "destino": None, "observacion": None})
    if llegado is not None:
        eventos.append({"fecha": doc["fecha_radicacion"],
                        "titulo": f"Responde al recibido {llegado['numero_radicado']}",
                        "actor": _nombre_usuario(doc["remitente_id"]), "destino": None, "observacion": None})
    return eventos


@bp.get("/bandeja")
@login_requerido
def ver_bandeja():
    filas, pag = paginar(D.bandeja(g.usuario))
    return render_template("bandeja.html", titulo="Bandeja de entrada", filas=filas, pag=pag,
                           etiquetas={"recibido": "RE", "otros": "OR"}, subtitulo="pendientes")


@bp.get("/mis-radicados")
@perfil_requerido(usuarios.RADICADOR, usuarios.ADMINISTRADOR)
def mis_radicados():
    filas, pag = paginar(D.radicados_por(g.usuario))
    return render_template("bandeja.html", titulo="Mis radicados", filas=filas, pag=pag,
                           etiquetas={"recibido": "RE", "otros": "OR"}, subtitulo="radicados por usted")


@bp.get("/<tipo>")
@login_requerido
def lista(tipo):
    _tipo_valido(tipo)
    archivado = None
    if tipo == "recibido":
        archivado = request.args.get("archivado") == "1"
    usuario_id = None if usuarios.puede_ver_todo(g.usuario) else g.usuario["id"]
    filas, pag = paginar(D.listar(tipo, usuario_id, archivado=archivado))
    return render_template("lista.html", titulo=TITULOS[tipo], tipo=tipo, filas=filas, pag=pag,
                           columnas=COLUMNAS[tipo], etiquetas=ETIQUETAS, archivado=archivado)


@bp.route("/<tipo>/nuevo", methods=["GET", "POST"])
@perfil_requerido(usuarios.RADICADOR, usuarios.ADMINISTRADOR)
def nuevo(tipo):
    _tipo_valido(tipo)
    valores, errores = {}, {}
    if request.method == "POST":
        try:
            datos = _leer_formulario(tipo, con_llegado=tipo == "enviado")
            numero_llegado = datos.pop("radicado_respuesta", None)
            if tipo in ("recibido", "otros"):
                datos["radicado_por_id"] = g.usuario["id"]
            llegado = None
            if tipo == "enviado":
                datos["remitente_id"] = g.usuario["id"]
                llegado = _llegado_seleccionado(numero_llegado)
            if llegado is not None:
                id_, numero = D.responder(llegado["id"], datos, g.usuario)
            else:
                id_, numero = D.crear(tipo, datos)
            session["radicado_nuevo"] = {"tipo": tipo, "id": id_, "numero": numero}
            return redirect(url_for("documentos.detalle", tipo=tipo, documento_id=id_))
        except ErrorValidacion as error:
            errores = error.errores
            valores = request.form
            flash("Revise los campos marcados en rojo.", "danger")
        except ValueError as error:
            flash(str(error), "danger")
            valores = request.form
    return render_template("formulario.html", titulo=f"Nuevo {TITULOS_SINGULAR[tipo]}",
                           campos=_campos_nuevo(tipo), valores=valores, errores=errores,
                           accion=url_for("documentos.nuevo", tipo=tipo), pdf=True, boton="Radicar")


@bp.get("/pendientes-recibidos")
@perfil_requerido(usuarios.RADICADOR, usuarios.ADMINISTRADOR)
def pendientes_recibidos():
    texto = (request.args.get("q") or "").strip()[:100]
    filas = D.buscar_pendientes(g.usuario, texto)
    return jsonify([{"numero": f["numero_radicado"], "origen": f["origen"], "asunto": f["asunto"]}
                    for f in filas])


def _llegado_seleccionado(numero):
    if numero is None:
        return None
    llegado = D.obtener_llegado_pendiente(numero, g.usuario)
    if llegado is None:
        raise ErrorValidacion({"radicado_respuesta":
                               "No encontramos un recibido pendiente con ese radicado en su bandeja."})
    return llegado


def _campos_nuevo(tipo):
    campos = _campos_formulario(tipo)
    if tipo == "enviado":
        campos.insert(0, {"name": "radicado_respuesta", "label": "Recibido que responde (radicado)",
                          "kind": "llegado", "required": False, "options": []})
    return campos


@bp.get("/<tipo>/<int:documento_id>")
@login_requerido
def detalle(tipo, documento_id):
    _tipo_valido(tipo)
    doc = D.obtener_autorizado(tipo, documento_id, g.usuario)
    if doc is None:
        abort(404)
    respuesta = None
    if tipo == "recibido" and doc["respuesta_enviado_id"]:
        respuesta = D.obtener("enviado", doc["respuesta_enviado_id"])
    llegado = D.llegado_de_despacho(documento_id) if tipo == "enviado" else None
    gestionable = False
    historial = []
    destinos = []
    if tipo in ("recibido", "otros"):
        historial = D.historial(tipo, documento_id)
        gestionable = not doc["archivado"] and D.puede_gestionar(tipo, doc, g.usuario)
        if gestionable:
            destinos = [u for u in usuarios.listar_activos() if u["id"] != doc[D.DOCUMENTOS[tipo]["dueno"]]]
    nuevo = session.pop("radicado_nuevo", None)
    if nuevo and (nuevo["tipo"] != tipo or nuevo["id"] != documento_id):
        nuevo = None
    if nuevo:
        url = url_for("documentos.detalle", tipo=tipo, documento_id=documento_id, _external=True)
        nuevo["qr"] = imagen_qr(url)
    return render_template("detalle.html", titulo=TITULOS_SINGULAR[tipo].capitalize(),
                           tipo=tipo, doc=doc, filas=_filas_detalle(tipo, doc),
                           respuesta=respuesta, llegado=llegado,
                           traza=_trazabilidad(tipo, doc, historial, respuesta, llegado),
                           gestionable=gestionable, destinos=destinos, gestiones=D.GESTIONES,
                           nuevo=nuevo, pdf_url=url_for("documentos.pdf", tipo=tipo, documento_id=documento_id))


@bp.post("/<tipo>/<int:documento_id>/gestionar")
@perfil_requerido(usuarios.RADICADOR, usuarios.ADMINISTRADOR)
def gestionar(tipo, documento_id):
    _tipo_valido(tipo)
    try:
        D.gestionar(tipo, documento_id, request.form.get("accion", ""),
                    _observacion(), g.usuario)
        flash("Gestión registrada.", "success")
    except PermissionError:
        abort(403)
    except ValueError as error:
        flash(str(error), "danger")
    return redirect(url_for("documentos.detalle", tipo=tipo, documento_id=documento_id))


@bp.post("/<tipo>/<int:documento_id>/trasladar")
@perfil_requerido(usuarios.RADICADOR, usuarios.ADMINISTRADOR)
def trasladar(tipo, documento_id):
    _tipo_valido(tipo)
    destino = request.form.get("destino_id", "")
    try:
        D.trasladar(tipo, documento_id, int(destino) if destino.isdigit() else None,
                    _observacion(), g.usuario)
        flash("Documento trasladado. Quedó registrado en su trazabilidad.", "success")
    except PermissionError:
        abort(403)
    except ValueError as error:
        flash(str(error), "danger")
    return redirect(url_for("documentos.detalle", tipo=tipo, documento_id=documento_id))


@bp.post("/<tipo>/<int:documento_id>/finalizar")
@perfil_requerido(usuarios.RADICADOR, usuarios.ADMINISTRADOR)
def finalizar(tipo, documento_id):
    _tipo_valido(tipo)
    try:
        D.finalizar(tipo, documento_id, _observacion(), g.usuario)
        flash("Documento finalizado y retirado de la bandeja.", "success")
    except PermissionError:
        abort(403)
    except ValueError as error:
        flash(str(error), "danger")
    return redirect(url_for("documentos.detalle", tipo=tipo, documento_id=documento_id))


@bp.get("/<tipo>/<int:documento_id>/pdf")
@login_requerido
def pdf(tipo, documento_id):
    _tipo_valido(tipo)
    doc = D.obtener_autorizado(tipo, documento_id, g.usuario)
    if doc is None:
        abort(404)
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], doc["archivo_pdf"],
                               mimetype="application/pdf")


@bp.route("/recibido/<int:documento_id>/responder", methods=["GET", "POST"])
@perfil_requerido(usuarios.RADICADOR, usuarios.ADMINISTRADOR)
def responder(documento_id):
    recibido = D.obtener_autorizado("recibido", documento_id, g.usuario)
    if recibido is None:
        abort(404)
    if not D.puede_gestionar("recibido", recibido, g.usuario):
        abort(403)
    if recibido["respuesta_enviado_id"]:
        flash("Este documento ya tiene respuesta.", "warning")
        return redirect(url_for("documentos.detalle", tipo="recibido", documento_id=documento_id))

    valores, errores = {}, {}
    if request.method == "POST":
        try:
            _, numero = D.responder(documento_id, _leer_formulario("enviado"), g.usuario)
            flash(f"Respuesta registrada con radicado {numero}.", "success")
            return redirect(url_for("documentos.detalle", tipo="recibido", documento_id=documento_id))
        except PermissionError:
            abort(403)
        except ErrorValidacion as error:
            errores = error.errores
            valores = request.form
            flash("Revise los campos marcados en rojo.", "danger")
        except ValueError as error:
            flash(str(error), "danger")
            valores = request.form
    return render_template("formulario.html",
                           titulo=f"Responder {recibido['numero_radicado']}",
                           campos=_campos_formulario("enviado"), valores=valores, errores=errores,
                           accion=url_for("documentos.responder", documento_id=documento_id), pdf=True)
