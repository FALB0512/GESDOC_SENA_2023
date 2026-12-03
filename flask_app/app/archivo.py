"""Archivo anual: un ZIP con un Excel por tipo de radicación y los PDF de ese año."""
import io
import os
import zipfile

from flask import current_app
from openpyxl import Workbook
from openpyxl.styles import Font

from .db import get_db
from .modelos import documentos as D
from .vistas.documentos import _filas_detalle, _trazabilidad

NOMBRES = {"recibido": "recibidos", "enviado": "enviados", "otros": "otros_recibidos"}
ENCABEZADOS_TRAZA = ["Radicado", "Fecha", "Evento", "Responsable", "Destino", "Observación"]


def documentos_del_anio(tipo, anio):
    tabla = D.DOCUMENTOS[tipo]["tabla"]
    return get_db().execute(
        f"SELECT * FROM {tabla} WHERE numero_radicado LIKE ? ORDER BY id", (f"%-{anio}-%",)
    ).fetchall()


def _hoja(libro, titulo, encabezados, filas):
    hoja = libro.create_sheet(titulo)
    hoja.append(encabezados)
    for celda in hoja[1]:
        celda.font = Font(bold=True)
    for fila in filas:
        hoja.append(list(fila))
    hoja.freeze_panes = "A2"
    if filas:
        hoja.auto_filter.ref = hoja.dimensions
    for columna in hoja.columns:
        ancho = max(len(str(c.value or "")) for c in columna)
        hoja.column_dimensions[columna[0].column_letter].width = min(max(ancho + 2, 12), 60)
    return hoja


def _libro_excel(tipo, anio, carpeta_pdf):
    libro = Workbook()
    libro.remove(libro.active)
    documentos, trazas = [], []
    for doc in documentos_del_anio(tipo, anio):
        pdf_existe = os.path.isfile(os.path.join(carpeta_pdf, doc["archivo_pdf"]))
        pares = _filas_detalle(tipo, doc) + [
            ("PDF incluido", "Sí" if pdf_existe else "No (archivo no encontrado)")]
        documentos.append(pares)
        historial = D.historial(tipo, doc["id"]) if tipo in ("recibido", "otros") else []
        respuesta = (D.obtener("enviado", doc["respuesta_enviado_id"])
                     if tipo == "recibido" and doc["respuesta_enviado_id"] else None)
        llegado = D.llegado_de_despacho(doc["id"]) if tipo == "enviado" else None
        for evento in _trazabilidad(tipo, doc, historial, respuesta, llegado):
            trazas.append([doc["numero_radicado"], evento["fecha"], evento["titulo"], evento["actor"],
                           evento["destino"] or "", evento["observacion"] or ""])
    if documentos:
        _hoja(libro, "Documentos", [etiqueta for etiqueta, _ in documentos[0]],
              [[valor if valor is not None else "" for _, valor in pares] for pares in documentos])
    else:
        _hoja(libro, "Documentos", ["Radicado"], [[f"Sin documentos radicados en {anio}."]])
    _hoja(libro, "Trazabilidad", ENCABEZADOS_TRAZA, trazas)
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


def generar_archivo_anual(anio):
    """Devuelve un ZIP en memoria con los Excel del año y los PDF que existan en disco."""
    carpeta_uploads = current_app.config["UPLOAD_FOLDER"]
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for tipo in D.DOCUMENTOS:
            zf.writestr(f"{NOMBRES[tipo]}_{anio}.xlsx", _libro_excel(tipo, anio, carpeta_uploads))
            for doc in documentos_del_anio(tipo, anio):
                origen = os.path.join(carpeta_uploads, doc["archivo_pdf"])
                if os.path.isfile(origen):
                    zf.write(origen, f"pdf/{NOMBRES[tipo]}/{doc['numero_radicado']}.pdf")
    buffer.seek(0)
    return buffer
