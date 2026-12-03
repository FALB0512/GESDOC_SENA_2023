from ..db import get_db

# Nombre de tabla permitido -> evita construir SQL con valores no controlados
CATALOGOS = ("ciudad", "dependencia", "tipo_documento")


def _validar_tabla(tabla):
    if tabla not in CATALOGOS:
        raise ValueError(f"Catálogo desconocido: {tabla}")


def listar(tabla):
    _validar_tabla(tabla)
    return get_db().execute(
        f"SELECT id, nombre FROM {tabla} ORDER BY nombre"
    ).fetchall()


def existe(tabla, nombre):
    _validar_tabla(tabla)
    return get_db().execute(
        f"SELECT 1 FROM {tabla} WHERE lower(nombre) = lower(?)", (nombre.strip(),)
    ).fetchone() is not None


def crear(tabla, nombre):
    _validar_tabla(tabla)
    nombre = (nombre or "").strip()
    if not nombre:
        raise ValueError("El nombre es obligatorio.")
    db = get_db()
    cursor = db.execute(f"INSERT INTO {tabla} (nombre) VALUES (?)", (nombre,))
    db.commit()
    return cursor.lastrowid
