from ..db import get_db
from .radicados import generar_radicado

# Cada tipo de documento: tabla, prefijo de radicado, campo de propietario
# (usuario al que pertenece el registro) y campos que acepta el INSERT.
DOCUMENTOS = {
    "recibido": {
        "tabla": "documento_recibido",
        "prefijo": "1",
        "dueno": "destinatario_id",
        "campos": (
            "fecha_creacion_documento", "nombre_entidad_persona", "asunto",
            "tipo_documento_id", "radicado_origen", "contenido", "anexos",
            "ciudad_id", "dependencia_id", "destinatario_id", "prioridad",
            "archivo_pdf", "correo_destinatario", "observaciones",
        ),
    },
    "enviado": {
        "tabla": "documento_enviado",
        "prefijo": "2",
        "dueno": "remitente_id",
        "campos": (
            "dependencia_id", "remitente_id", "asunto", "anexos",
            "nombre_destinatario", "ciudad_id", "tipo_documento_id",
            "observaciones", "archivo_pdf",
        ),
    },
    "otros": {
        "tabla": "otros_radicados",
        "prefijo": "3",
        "dueno": "funcionario_destino_id",
        "campos": (
            "nombre_remitente", "funcionario_destino_id", "radicado_origen",
            "tipo_documento_id", "prioridad", "ciudad_id", "anexos",
            "dependencia_id", "archivo_pdf", "correo_destinatario",
        ),
    },
}


def _config(tipo):
    if tipo not in DOCUMENTOS:
        raise ValueError(f"Tipo de documento desconocido: {tipo}")
    return DOCUMENTOS[tipo]


def crear(tipo, datos):
    """Crea el documento con su radicado. Devuelve (id, numero_radicado)."""
    cfg = _config(tipo)
    valores = {campo: datos[campo] for campo in cfg["campos"] if campo in datos}
    db = get_db()
    try:
        valores["numero_radicado"] = generar_radicado(cfg["prefijo"])
        columnas = ", ".join(valores)
        marcadores = ", ".join("?" * len(valores))
        cursor = db.execute(
            f"INSERT INTO {cfg['tabla']} ({columnas}) VALUES ({marcadores})",
            list(valores.values()),
        )
        db.commit()
    except Exception:
        db.rollback()
        raise
    return cursor.lastrowid, valores["numero_radicado"]


def obtener(tipo, documento_id):
    cfg = _config(tipo)
    return get_db().execute(
        f"SELECT * FROM {cfg['tabla']} WHERE id = ?", (documento_id,)
    ).fetchone()


def listar(tipo, usuario_id=None):
    """Lista documentos. Si usuario_id es None devuelve todos (superusuario)."""
    cfg = _config(tipo)
    sql = f"SELECT * FROM {cfg['tabla']}"
    parametros = []
    if usuario_id is not None:
        sql += f" WHERE {cfg['dueno']} = ?"
        parametros.append(usuario_id)
    sql += " ORDER BY id DESC"
    return get_db().execute(sql, parametros).fetchall()
