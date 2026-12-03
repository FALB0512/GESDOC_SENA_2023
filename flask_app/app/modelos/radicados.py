from datetime import date

from ..db import get_db


def generar_radicado(prefijo):
    """Devuelve el siguiente número con formato PREFIJO-AÑO-NNNN.

    Debe llamarse dentro de la misma transacción que el INSERT del documento:
    si el INSERT falla, el contador también se revierte.
    """
    anio = date.today().year
    db = get_db()
    db.execute(
        "INSERT OR IGNORE INTO secuencia_radicado (prefijo, anio, ultimo_numero) VALUES (?, ?, 0)",
        (prefijo, anio),
    )
    db.execute(
        "UPDATE secuencia_radicado SET ultimo_numero = ultimo_numero + 1 "
        "WHERE prefijo = ? AND anio = ?",
        (prefijo, anio),
    )
    (numero,) = db.execute(
        "SELECT ultimo_numero FROM secuencia_radicado WHERE prefijo = ? AND anio = ?",
        (prefijo, anio),
    ).fetchone()
    return f"{prefijo}-{anio}-{numero:04d}"
