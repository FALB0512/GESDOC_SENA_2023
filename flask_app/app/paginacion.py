from urllib.parse import urlencode

from flask import request, url_for

POR_PAGINA = 10


def _enlace(pagina):
    """URL de la misma vista con los filtros actuales y la página indicada."""
    args = request.args.to_dict()
    args.pop("parcial", None)
    args["pagina"] = pagina
    return url_for(request.endpoint, **(request.view_args or {})) + "?" + urlencode(args)


def paginar(filas):
    """Devuelve la página solicitada de la lista y los datos para los controles de paginación."""
    total = len(filas)
    paginas = max(1, -(-total // POR_PAGINA))
    pagina = min(max(request.args.get("pagina", 1, type=int), 1), paginas)
    inicio = (pagina - 1) * POR_PAGINA
    pag = {
        "pagina": pagina,
        "paginas": paginas,
        "total": total,
        "desde": inicio + 1 if total else 0,
        "hasta": min(inicio + POR_PAGINA, total),
        "numeros": [(n, _enlace(n)) for n in range(max(1, pagina - 2), min(paginas, pagina + 2) + 1)],
        "anterior": _enlace(pagina - 1) if pagina > 1 else None,
        "siguiente": _enlace(pagina + 1) if pagina < paginas else None,
    }
    return filas[inicio:inicio + POR_PAGINA], pag
