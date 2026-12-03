from ..db import get_db

# Nombre de tabla permitido -> evita construir SQL con valores no controlados
CATALOGOS = ("ciudad", "dependencia", "tipo_documento")
# Tablas de documentos que pueden referenciar un catálogo (columna <tabla>_id)
DOCUMENTOS = ("documento_recibido", "documento_enviado", "otros_radicados")


def _validar_tabla(tabla):
    if tabla not in CATALOGOS:
        raise ValueError(f"Catálogo desconocido: {tabla}")


def listar(tabla):
    _validar_tabla(tabla)
    return get_db().execute(
        f"SELECT id, nombre FROM {tabla} ORDER BY nombre"
    ).fetchall()


def obtener(tabla, registro_id):
    _validar_tabla(tabla)
    return get_db().execute(
        f"SELECT id, nombre FROM {tabla} WHERE id = ?", (registro_id,)
    ).fetchone()


def existe(tabla, nombre, excepto_id=0):
    _validar_tabla(tabla)
    return get_db().execute(
        f"SELECT 1 FROM {tabla} WHERE lower(nombre) = lower(?) AND id != ?",
        (nombre.strip(), excepto_id),
    ).fetchone() is not None


def en_uso(tabla, registro_id):
    """Cantidad de documentos que usan este registro del catálogo."""
    _validar_tabla(tabla)
    db = get_db()
    total = 0
    for documento in DOCUMENTOS:
        total += db.execute(
            f"SELECT COUNT(*) FROM {documento} WHERE {tabla}_id = ?", (registro_id,)
        ).fetchone()[0]
    return total


def crear(tabla, nombre):
    _validar_tabla(tabla)
    nombre = (nombre or "").strip()
    if not nombre:
        raise ValueError("El nombre es obligatorio.")
    db = get_db()
    cursor = db.execute(f"INSERT INTO {tabla} (nombre) VALUES (?)", (nombre,))
    db.commit()
    return cursor.lastrowid


def actualizar(tabla, registro_id, nombre):
    _validar_tabla(tabla)
    nombre = (nombre or "").strip()
    if not nombre:
        raise ValueError("El nombre es obligatorio.")
    db = get_db()
    db.execute(f"UPDATE {tabla} SET nombre = ? WHERE id = ?", (nombre, registro_id))
    db.commit()


def eliminar(tabla, registro_id):
    _validar_tabla(tabla)
    db = get_db()
    db.execute(f"DELETE FROM {tabla} WHERE id = ?", (registro_id,))
    db.commit()
