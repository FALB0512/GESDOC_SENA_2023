from werkzeug.security import generate_password_hash

from ..db import get_db

RADICADOR = "radicador"
ADMINISTRADOR = "administrador"
AUDITOR = "auditor"
PERFILES = (RADICADOR, ADMINISTRADOR, AUDITOR)


def puede_radicar(usuario):
    """Radicar y responder: radicador y administrador. El auditor solo consulta."""
    return usuario["perfil"] in (RADICADOR, ADMINISTRADOR)


def puede_ver_todo(usuario):
    """Ver documentos de todos los usuarios: administrador y auditor."""
    return usuario["perfil"] in (ADMINISTRADOR, AUDITOR)


def crear(usuario, clave, nombre="", apellido="", correo="", perfil=RADICADOR):
    usuario = (usuario or "").strip()
    if not usuario:
        raise ValueError("El usuario es obligatorio.")
    if len(clave or "") < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    if perfil not in PERFILES:
        raise ValueError("El perfil seleccionado no es válido.")
    db = get_db()
    cursor = db.execute(
        "INSERT INTO usuario (username, password_hash, nombre, apellido, correo, perfil) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (usuario, generate_password_hash(clave), nombre, apellido, correo, perfil),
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
