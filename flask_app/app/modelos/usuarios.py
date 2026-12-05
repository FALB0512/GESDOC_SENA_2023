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


def crear(usuario, clave, nombre="", apellido="", correo="", perfil=RADICADOR, debe_cambiar_clave=0):
    usuario = (usuario or "").strip()
    if not usuario:
        raise ValueError("El usuario es obligatorio.")
    if len(clave or "") < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    if perfil not in PERFILES:
        raise ValueError("El perfil seleccionado no es válido.")
    db = get_db()
    cursor = db.execute(
        "INSERT INTO usuario (username, password_hash, nombre, apellido, correo, perfil, debe_cambiar_clave) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (usuario, generate_password_hash(clave), nombre, apellido, correo, perfil, debe_cambiar_clave),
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


def actualizar(usuario_id, nombre="", apellido="", correo="", perfil=RADICADOR, clave=None):
    """Edita datos y perfil. El nombre de usuario no cambia; la clave solo si se indica."""
    if perfil not in PERFILES:
        raise ValueError("El perfil seleccionado no es válido.")
    db = get_db()
    if clave:
        db.execute(
            "UPDATE usuario SET nombre = ?, apellido = ?, correo = ?, perfil = ?, password_hash = ?, "
            "debe_cambiar_clave = 1 WHERE id = ?",
            (nombre, apellido, correo, perfil, generate_password_hash(clave), usuario_id),
        )
    else:
        db.execute(
            "UPDATE usuario SET nombre = ?, apellido = ?, correo = ?, perfil = ? WHERE id = ?",
            (nombre, apellido, correo, perfil, usuario_id),
        )
    db.commit()


def cambiar_clave(usuario_id, clave):
    """El propio usuario define su clave; deja de estar pendiente de cambio."""
    db = get_db()
    db.execute(
        "UPDATE usuario SET password_hash = ?, debe_cambiar_clave = 0 WHERE id = ?",
        (generate_password_hash(clave), usuario_id),
    )
    db.commit()


def cambiar_activo(usuario_id, activo):
    db = get_db()
    db.execute("UPDATE usuario SET activo = ? WHERE id = ?", (1 if activo else 0, usuario_id))
    db.commit()


def eliminar(usuario_id):
    db = get_db()
    db.execute("DELETE FROM usuario WHERE id = ?", (usuario_id,))
    db.commit()


def movimientos_asociados(usuario_id):
    """Documentos y movimientos vinculados al usuario. Si existen, no se puede eliminar."""
    db = get_db()
    consultas = (
        "SELECT COUNT(*) FROM documento_recibido WHERE destinatario_id = :id OR radicado_por_id = :id",
        "SELECT COUNT(*) FROM documento_enviado WHERE remitente_id = :id",
        "SELECT COUNT(*) FROM otros_radicados WHERE funcionario_destino_id = :id OR radicado_por_id = :id",
        "SELECT COUNT(*) FROM movimiento WHERE usuario_id = :id",
    )
    return sum(db.execute(sql, {"id": usuario_id}).fetchone()[0] for sql in consultas)


def administradores_activos():
    return get_db().execute(
        "SELECT COUNT(*) FROM usuario WHERE perfil = ? AND activo = 1", (ADMINISTRADOR,)
    ).fetchone()[0]
