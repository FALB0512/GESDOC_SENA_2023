from .. import correos
from ..db import get_db
from . import usuarios
from .radicados import generar_radicado

# Tipos que notifican al funcionario por correo al crearse (como el post_save de Django)
NOTIFICADOS = ("recibido", "otros")

# Cada tipo de documento: tabla, prefijo de radicado, campo de propietario
# (usuario al que pertenece el registro) y campos que acepta el INSERT.
DOCUMENTOS = {
    "recibido": {
        "tabla": "documento_recibido",
        "prefijo": "RE",
        "dueno": "destinatario_id",
        "campos": (
            "fecha_creacion_documento", "nombre_entidad_persona", "asunto",
            "tipo_documento_id", "radicado_origen", "contenido", "anexos",
            "ciudad_id", "dependencia_id", "destinatario_id", "prioridad",
            "archivo_pdf", "correo_destinatario", "observaciones", "radicado_por_id",
        ),
    },
    "enviado": {
        "tabla": "documento_enviado",
        "prefijo": "EN",
        "dueno": "remitente_id",
        "campos": (
            "dependencia_id", "remitente_id", "asunto", "anexos",
            "nombre_destinatario", "ciudad_id", "tipo_documento_id",
            "observaciones", "archivo_pdf",
        ),
    },
    "otros": {
        "tabla": "otros_radicados",
        "prefijo": "OR",
        "dueno": "funcionario_destino_id",
        "campos": (
            "nombre_remitente", "funcionario_destino_id", "radicado_origen",
            "tipo_documento_id", "prioridad", "ciudad_id", "anexos",
            "dependencia_id", "archivo_pdf", "correo_destinatario", "radicado_por_id",
        ),
    },
}

GESTIONES = {"revision": "Para revisión", "informativo": "Informativo", "respuesta": "Para respuesta"}


def _config(tipo):
    if tipo not in DOCUMENTOS:
        raise ValueError(f"Tipo de documento desconocido: {tipo}")
    return DOCUMENTOS[tipo]


# Campos obligatorios según el formulario original de Django
REQUERIDOS = {
    "recibido": ("nombre_entidad_persona", "asunto", "radicado_origen", "contenido",
                 "fecha_creacion_documento", "anexos", "destinatario_id",
                 "archivo_pdf", "correo_destinatario"),
    "enviado": ("remitente_id", "asunto", "anexos", "nombre_destinatario", "archivo_pdf"),
    "otros": ("nombre_remitente", "funcionario_destino_id", "radicado_origen",
              "anexos", "archivo_pdf", "correo_destinatario"),
}


def _validar_requeridos(tipo, datos):
    faltan = [c for c in REQUERIDOS[tipo] if datos.get(c) in (None, "")]
    if faltan:
        raise ValueError("Faltan campos obligatorios: " + ", ".join(faltan))


def _insertar(tipo, datos):
    """INSERT sin commit: lo gestiona quien llama, dentro de su transacción."""
    cfg = _config(tipo)
    valores = {campo: datos[campo] for campo in cfg["campos"] if campo in datos}
    valores["numero_radicado"] = generar_radicado(cfg["prefijo"])
    columnas = ", ".join(valores)
    marcadores = ", ".join("?" * len(valores))
    cursor = get_db().execute(
        f"INSERT INTO {cfg['tabla']} ({columnas}) VALUES ({marcadores})",
        list(valores.values()),
    )
    return cursor.lastrowid, valores["numero_radicado"]


def crear(tipo, datos):
    """Crea el documento con su radicado. Devuelve (id, numero_radicado)."""
    _validar_requeridos(tipo, datos)
    db = get_db()
    try:
        resultado = _insertar(tipo, datos)
        db.commit()
    except Exception:
        db.rollback()
        raise
    if tipo in NOTIFICADOS:
        _notificar(tipo, datos, resultado[1])
    return resultado


def _notificar(tipo, datos, numero):
    funcionario = usuarios.obtener(datos[_config(tipo)["dueno"]])
    nombre = f"{funcionario['nombre']} {funcionario['apellido']}".strip() or funcionario["username"]
    prioridad = datos.get("prioridad", "Media")
    enviar = correos.notificar_recibido if tipo == "recibido" else correos.notificar_otros
    enviar(nombre, datos["correo_destinatario"], numero, prioridad)


def responder(recibido_id, datos, usuario):
    """Crea un documento enviado como respuesta a un recibido y lo archiva.

    Solo el destinatario del recibido (o un administrador) puede responderlo.
    """
    if not usuarios.puede_radicar(usuario):
        raise PermissionError("Su perfil no permite radicar documentos.")
    recibido = obtener_autorizado("recibido", recibido_id, usuario)
    if recibido is None or not puede_gestionar("recibido", recibido, usuario):
        raise PermissionError("No tiene acceso a ese documento recibido.")
    if recibido["respuesta_enviado_id"] is not None:
        raise ValueError("Ese documento ya tiene una respuesta.")

    datos = dict(datos, remitente_id=usuario["id"])
    _validar_requeridos("enviado", datos)
    db = get_db()
    try:
        enviado_id, numero = _insertar("enviado", datos)
        db.execute(
            "UPDATE documento_recibido SET respuesta_enviado_id = ?, archivado = 1 WHERE id = ?",
            (enviado_id, recibido_id),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    return enviado_id, numero


def obtener(tipo, documento_id):
    cfg = _config(tipo)
    return get_db().execute(
        f"SELECT * FROM {cfg['tabla']} WHERE id = ?", (documento_id,)
    ).fetchone()


def obtener_autorizado(tipo, documento_id, usuario):
    """Devuelve el documento si el usuario puede verlo: administrador, auditor,
    su dueño actual o quien lo radicó (para seguir su trazabilidad)."""
    fila = obtener(tipo, documento_id)
    if fila is None:
        return None
    if (usuarios.puede_ver_todo(usuario)
            or fila[_config(tipo)["dueno"]] == usuario["id"]
            or ("radicado_por_id" in fila.keys() and fila["radicado_por_id"] == usuario["id"])):
        return fila
    return None


def puede_gestionar(tipo, fila, usuario):
    """Gestionar, trasladar o responder: el dueño actual o un administrador.
    El auditor y quien solo radicó el documento no pueden actuar sobre él."""
    if usuario["perfil"] == usuarios.ADMINISTRADOR:
        return True
    if usuario["perfil"] == usuarios.AUDITOR:
        return False
    return fila[_config(tipo)["dueno"]] == usuario["id"]


def _movimiento(tipo, documento_id, usuario_id, accion, observacion=None, destinatario_id=None):
    get_db().execute(
        "INSERT INTO movimiento (tipo_documento, documento_id, usuario_id, accion, "
        "destinatario_id, observacion) VALUES (?, ?, ?, ?, ?, ?)",
        (tipo, documento_id, usuario_id, accion, destinatario_id, observacion),
    )


def _documento_gestionable(tipo, documento_id, usuario):
    """Documento activo sobre el que el usuario puede actuar, o error."""
    if tipo not in ("recibido", "otros"):
        raise ValueError("Solo los recibidos y otros recibidos se gestionan.")
    fila = obtener_autorizado(tipo, documento_id, usuario)
    if fila is None or not puede_gestionar(tipo, fila, usuario):
        raise PermissionError("No tiene permiso para gestionar este documento.")
    if fila["archivado"]:
        raise ValueError("El documento está finalizado o archivado.")
    return fila


def gestionar(tipo, documento_id, accion, observacion, usuario):
    """Marca la gestión del documento (revisión, informativo o para respuesta)."""
    if accion not in GESTIONES:
        raise ValueError("La gestión seleccionada no es válida.")
    _documento_gestionable(tipo, documento_id, usuario)
    db = get_db()
    try:
        db.execute(f"UPDATE {_config(tipo)['tabla']} SET gestion = ? WHERE id = ?",
                   (accion, documento_id))
        _movimiento(tipo, documento_id, usuario["id"], accion, observacion)
        db.commit()
    except Exception:
        db.rollback()
        raise


def trasladar(tipo, documento_id, destino_id, observacion, usuario):
    """Pasa el documento a otro usuario activo; queda registrado en su trazabilidad."""
    fila = _documento_gestionable(tipo, documento_id, usuario)
    if not observacion:
        raise ValueError("Indique el motivo del traslado.")
    destino = usuarios.obtener(destino_id) if destino_id else None
    if destino is None or not destino["activo"]:
        raise ValueError("Seleccione un funcionario activo como destino.")
    if destino["id"] == fila[_config(tipo)["dueno"]]:
        raise ValueError("El documento ya está asignado a ese funcionario.")
    db = get_db()
    try:
        db.execute(
            f"UPDATE {_config(tipo)['tabla']} SET {_config(tipo)['dueno']} = ?, gestion = NULL WHERE id = ?",
            (destino["id"], documento_id),
        )
        _movimiento(tipo, documento_id, usuario["id"], "traslado", observacion, destino["id"])
        db.commit()
    except Exception:
        db.rollback()
        raise


def finalizar(tipo, documento_id, observacion, usuario):
    """Saca el documento de la bandeja sin cambiar sus registros."""
    _documento_gestionable(tipo, documento_id, usuario)
    db = get_db()
    try:
        db.execute(f"UPDATE {_config(tipo)['tabla']} SET archivado = 1 WHERE id = ?", (documento_id,))
        _movimiento(tipo, documento_id, usuario["id"], "finalizado", observacion)
        db.commit()
    except Exception:
        db.rollback()
        raise


def historial(tipo, documento_id):
    """Trazabilidad del documento, de la más reciente a la más antigua."""
    return get_db().execute(
        "SELECT m.accion, m.observacion, m.fecha, "
        "a.username AS actor, a.nombre AS actor_nombre, a.apellido AS actor_apellido, "
        "d.username AS destino, d.nombre AS destino_nombre, d.apellido AS destino_apellido "
        "FROM movimiento m "
        "JOIN usuario a ON a.id = m.usuario_id "
        "LEFT JOIN usuario d ON d.id = m.destinatario_id "
        "WHERE m.tipo_documento = ? AND m.documento_id = ? ORDER BY m.id DESC",
        (tipo, documento_id),
    ).fetchall()


def radicados_por(usuario):
    """Llegados y otros documentos que radicó el usuario, sin importar a quién se asignaron."""
    return get_db().execute(
        "SELECT * FROM ("
        "SELECT 'recibido' AS tipo, id, numero_radicado, fecha_recibido, "
        "nombre_entidad_persona AS origen, asunto AS resumen, prioridad, gestion, archivado "
        "FROM documento_recibido WHERE radicado_por_id = :uid "
        "UNION ALL "
        "SELECT 'otros', id, numero_radicado, fecha_recibido, nombre_remitente, "
        "radicado_origen, prioridad, gestion, archivado "
        "FROM otros_radicados WHERE radicado_por_id = :uid"
        ") ORDER BY fecha_recibido DESC, numero_radicado DESC",
        {"uid": usuario["id"]},
    ).fetchall()


def listar(tipo, usuario_id=None, archivado=None):
    """Lista documentos. Si usuario_id es None devuelve todos (superusuario).

    archivado: solo para 'recibido'. False = activos, True = archivados.
    """
    cfg = _config(tipo)
    condiciones, parametros = [], []
    if usuario_id is not None:
        condiciones.append(f"{cfg['dueno']} = ?")
        parametros.append(usuario_id)
    if archivado is not None:
        if tipo != "recibido":
            raise ValueError("Solo los documentos recibidos se archivan.")
        condiciones.append("archivado = ?")
        parametros.append(int(archivado))
    sql = f"SELECT * FROM {cfg['tabla']}"
    if condiciones:
        sql += " WHERE " + " AND ".join(condiciones)
    sql += " ORDER BY id DESC"
    return get_db().execute(sql, parametros).fetchall()


def anios_disponibles():
    """Años con documentos radicados, del más reciente al más antiguo."""
    sql = " UNION ".join(
        f"SELECT substr(numero_radicado, 4, 4) AS anio FROM {cfg['tabla']}" for cfg in DOCUMENTOS.values())
    filas = get_db().execute(f"SELECT DISTINCT anio FROM ({sql}) ORDER BY anio DESC").fetchall()
    return [int(f["anio"]) for f in filas]


def buscar_general(usuario, texto="", tipo="todos", estado="todos", anio=None, limite=500):
    """Todos los documentos visibles para el usuario, con búsqueda y filtros.

    Administrador y auditor ven todo; los demás, lo que radicaron o tienen asignado.
    """
    global_ = usuarios.puede_ver_todo(usuario)
    partes = []
    if tipo in ("todos", "recibido"):
        filtro = "" if global_ else " AND (destinatario_id = :uid OR radicado_por_id = :uid)"
        if estado != "todos":
            filtro += " AND archivado = " + ("1" if estado == "archivados" else "0")
        partes.append(
            "SELECT 'recibido' AS tipo, id, numero_radicado, fecha_recibido AS fecha, "
            "nombre_entidad_persona AS origen, asunto, prioridad, archivado, gestion "
            f"FROM documento_recibido WHERE 1=1{filtro}")
    if tipo in ("todos", "enviado") and estado != "archivados":
        filtro = "" if global_ else " AND remitente_id = :uid"
        partes.append(
            "SELECT 'enviado' AS tipo, id, numero_radicado, fecha_radicacion AS fecha, "
            "nombre_destinatario AS origen, asunto, NULL AS prioridad, 0 AS archivado, NULL AS gestion "
            f"FROM documento_enviado WHERE 1=1{filtro}")
    if tipo in ("todos", "otros"):
        filtro = "" if global_ else " AND (funcionario_destino_id = :uid OR radicado_por_id = :uid)"
        if estado != "todos":
            filtro += " AND archivado = " + ("1" if estado == "archivados" else "0")
        partes.append(
            "SELECT 'otros' AS tipo, id, numero_radicado, fecha_recibido AS fecha, "
            "nombre_remitente AS origen, radicado_origen AS asunto, prioridad, archivado, gestion "
            f"FROM otros_radicados WHERE 1=1{filtro}")
    if not partes:
        return []
    sql = "SELECT * FROM (" + " UNION ALL ".join(partes) + ") WHERE 1=1"
    parametros = {"uid": usuario["id"], "limite": limite}
    if texto:
        sql += " AND (numero_radicado LIKE :q OR origen LIKE :q OR asunto LIKE :q)"
        parametros["q"] = f"%{texto}%"
    if anio:
        sql += " AND numero_radicado LIKE :anio"
        parametros["anio"] = f"%-{anio}-%"
    sql += " ORDER BY fecha DESC, numero_radicado DESC LIMIT :limite"
    return get_db().execute(sql, parametros).fetchall()


def bandeja(usuario):
    """Documentos activos asignados al usuario: llegados sin archivar y otros radicados.

    Administrador y auditor reciben la bandeja general (todos los activos).
    """
    global_ = usuarios.puede_ver_todo(usuario)
    filtro_llegados = "" if global_ else " AND destinatario_id = :uid"
    filtro_otros = " AND funcionario_destino_id = :uid" if not global_ else ""
    sql = (
        "SELECT * FROM ("
        "SELECT 'recibido' AS tipo, id, numero_radicado, fecha_recibido, "
        "nombre_entidad_persona AS origen, asunto AS resumen, prioridad, gestion "
        f"FROM documento_recibido WHERE archivado = 0{filtro_llegados} "
        "UNION ALL "
        "SELECT 'otros', id, numero_radicado, fecha_recibido, "
        "nombre_remitente, radicado_origen, prioridad, gestion "
        f"FROM otros_radicados WHERE archivado = 0{filtro_otros}"
        ") ORDER BY fecha_recibido DESC, numero_radicado DESC"
    )
    return get_db().execute(sql, {"uid": usuario["id"]}).fetchall()


def buscar_pendientes(usuario, texto="", limite=20):
    """Recibidos activos de la bandeja que coinciden con el texto (para responder)."""
    filtro = "" if usuarios.puede_ver_todo(usuario) else " AND destinatario_id = :uid"
    sql = ("SELECT id, numero_radicado, nombre_entidad_persona AS origen, asunto "
           f"FROM documento_recibido WHERE archivado = 0{filtro}")
    parametros = {"uid": usuario["id"], "limite": limite}
    if texto:
        sql += " AND (numero_radicado LIKE :q OR nombre_entidad_persona LIKE :q OR asunto LIKE :q)"
        parametros["q"] = f"%{texto}%"
    sql += " ORDER BY fecha_recibido DESC, numero_radicado DESC LIMIT :limite"
    return get_db().execute(sql, parametros).fetchall()


def obtener_llegado_pendiente(numero_radicado, usuario):
    """Llegado sin archivar con ese radicado, solo si el usuario tiene acceso a él."""
    fila = get_db().execute(
        "SELECT id FROM documento_recibido WHERE numero_radicado = ? AND archivado = 0",
        (numero_radicado,),
    ).fetchone()
    return obtener_autorizado("recibido", fila["id"], usuario) if fila else None


def llegado_de_despacho(enviado_id):
    """Llegado al que responde un documento despachado (o None)."""
    return get_db().execute(
        "SELECT * FROM documento_recibido WHERE respuesta_enviado_id = ?", (enviado_id,)
    ).fetchone()
