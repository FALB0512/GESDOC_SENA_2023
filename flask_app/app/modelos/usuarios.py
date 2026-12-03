from werkzeug.security import generate_password_hash

from ..db import get_db


def crear(usuario, clave, nombre="", apellido="", correo="", es_admin=False):
    usuario = (usuario or "").strip()
    if not usuario:
        raise ValueError("El usuario es obligatorio.")
    if len(clave or "") < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    db = get_db()
    cursor = db.execute(
        "INSERT INTO usuario (username, password_hash, nombre, apellido, correo, es_admin) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (usuario, generate_password_hash(clave), nombre, apellido, correo, int(es_admin)),
    )
    db.commit()
    return cursor.lastrowid


def buscar_por_username(usuario):
    return get_db().execute(
        "SELECT * FROM usuario WHERE username = ?", (usuario,)
    ).fetchone()


def obtener(usuario_id):
    return get_db().execute(
        "SELECT * FROM usuario WHERE id = ?", (usuario_id,)
    ).fetchone()


def listar_activos():
    return get_db().execute(
        "SELECT * FROM usuario WHERE activo = 1 ORDER BY nombre, username"
    ).fetchall()


def listar_todos():
    return get_db().execute("SELECT * FROM usuario ORDER BY username").fetchall()
