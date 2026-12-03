from datetime import date

from ..db import get_db


def generar_radicado(prefijo):
    """Devuelve el siguiente número con formato PREFIJO-AÑO-NNNN.

    Debe llamarse dentro de la misma transacción que el INSERT del documento:
    si el INSERT falla, el contador también se revierte.
    """
    db = get_db()
    db.execute(
        "INSERT OR IGNORE INTO secuencia_radicado (prefijo, ultimo_numero) VALUES (?, 0)",
        (prefijo,),
    )
    db.execute(
        "UPDATE secuencia_radicado SET ultimo_numero = ultimo_numero + 1 WHERE prefijo = ?",
        (prefijo,),
    )
    (numero,) = db.execute(
        "SELECT ultimo_numero FROM secuencia_radicado WHERE prefijo = ?",
        (prefijo,),
    ).fetchone()
    return f"{prefijo}-{date.today().year}-{numero:04d}"
