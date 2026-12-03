from datetime import date

from ..db import get_db
from . import documentos as D
from . import usuarios

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
GESTIONES = {"revision": "Para revisión", "informativo": "Informativo", "respuesta": "Para respuesta"}


def _filtros(usuario):
    """Filtros de alcance: administrador y auditor ven todo; el radicador, lo que radicó."""
    if usuarios.puede_ver_todo(usuario):
        return "1=1", "1=1", "1=1"
    return ("radicado_por_id = :uid", "radicado_por_id = :uid", "remitente_id = :uid")


def _scalar(sql, params):
    return get_db().execute(sql, params).fetchone()[0]


def resumen(usuario):
    f_rec, f_otr, f_env = _filtros(usuario)
    p = {"uid": usuario["id"]}
    kpis = {
        "llegados": _scalar(f"SELECT COUNT(*) FROM documento_recibido WHERE archivado = 0 AND {f_rec}", p),
        "llegados_archivados": _scalar(f"SELECT COUNT(*) FROM documento_recibido WHERE archivado = 1 AND {f_rec}", p),
        "despachados": _scalar(f"SELECT COUNT(*) FROM documento_enviado WHERE {f_env}", p),
        "otros": _scalar(f"SELECT COUNT(*) FROM otros_radicados WHERE archivado = 0 AND {f_otr}", p),
        "otros_finalizados": _scalar(f"SELECT COUNT(*) FROM otros_radicados WHERE archivado = 1 AND {f_otr}", p),
        "pendientes": len(D.bandeja(usuario)),
    }
    if usuarios.puede_ver_todo(usuario):
        kpis["usuarios"] = _scalar("SELECT COUNT(*) FROM usuario WHERE activo = 1", {})
    return kpis


def por_mes(usuario, anio=None):
    anio = str(anio or date.today().year)
    f_rec, f_otr, f_env = _filtros(usuario)
    p = {"uid": usuario["id"], "anio": anio}

    def serie(tabla, columna, filtro):
        filas = get_db().execute(
            f"SELECT CAST(strftime('%m', {columna}) AS INTEGER) AS mes, COUNT(*) AS total "
            f"FROM {tabla} WHERE strftime('%Y', {columna}) = :anio AND {filtro} GROUP BY mes", p
        ).fetchall()
        valores = [0] * 12
        for fila in filas:
            valores[fila["mes"] - 1] = fila["total"]
        return valores

    return {
        "anio": anio,
        "meses": MESES,
        "llegados": serie("documento_recibido", "fecha_recibido", f_rec),
        "despachados": serie("documento_enviado", "fecha_radicacion", f_env),
        "otros": serie("otros_radicados", "fecha_recibido", f_otr),
    }


def por_prioridad(usuario):
    f_rec, f_otr, _ = _filtros(usuario)
    filas = get_db().execute(
        f"SELECT prioridad, COUNT(*) AS total FROM ("
        f"SELECT prioridad FROM documento_recibido WHERE archivado = 0 AND {f_rec} "
        f"UNION ALL SELECT prioridad FROM otros_radicados WHERE archivado = 0 AND {f_otr}"
        ") GROUP BY prioridad",
        {"uid": usuario["id"]},
    ).fetchall()
    conteo = {"Alta": 0, "Media": 0, "Baja": 0}
    for fila in filas:
        conteo[fila["prioridad"]] = fila["total"]
    return conteo


def gestion_bandeja(usuario):
    conteo = {nombre: 0 for nombre in GESTIONES.values()}
    conteo["Sin gestionar"] = 0
    for fila in D.bandeja(usuario):
        etiqueta = GESTIONES.get(fila["gestion"], "Sin gestionar")
        conteo[etiqueta] += 1
    return conteo


def actividad_reciente(usuario, limite=8):
    global_ = usuarios.puede_ver_todo(usuario)
    filtro = "1=1" if global_ else (
        "r.radicado_por_id = :uid OR r.destinatario_id = :uid "
        "OR o.radicado_por_id = :uid OR o.funcionario_destino_id = :uid")
    return get_db().execute(
        "SELECT m.accion, m.fecha, m.tipo_documento, m.documento_id, u.username AS actor, "
        "COALESCE(r.numero_radicado, o.numero_radicado) AS numero "
        "FROM movimiento m "
        "JOIN usuario u ON u.id = m.usuario_id "
        "LEFT JOIN documento_recibido r ON m.tipo_documento = 'recibido' AND r.id = m.documento_id "
        "LEFT JOIN otros_radicados o ON m.tipo_documento = 'otros' AND o.id = m.documento_id "
        f"WHERE {filtro} ORDER BY m.id DESC LIMIT :limite",
        {"uid": usuario["id"], "limite": limite},
    ).fetchall()


def usuarios_por_perfil():
    filas = get_db().execute(
        "SELECT perfil, COUNT(*) AS total FROM usuario WHERE activo = 1 GROUP BY perfil"
    ).fetchall()
    conteo = {perfil: 0 for perfil in usuarios.PERFILES}
    for fila in filas:
        conteo[fila["perfil"]] = fila["total"]
    return conteo


def panel(usuario):
    """Todos los datos del panel de inicio para el usuario indicado."""
    datos = {
        "kpis": resumen(usuario),
        "mensual": por_mes(usuario),
        "prioridades": por_prioridad(usuario),
        "gestion": gestion_bandeja(usuario),
        "actividad": actividad_reciente(usuario),
        "global": usuarios.puede_ver_todo(usuario),
    }
    if usuarios.puede_ver_todo(usuario):
        datos["perfiles"] = usuarios_por_perfil()
    return datos
