import secrets
from pathlib import Path

from flask import current_app

CABECERA_PDF = b"%PDF-"


def validar_pdf(archivo):
    """Comprueba que sea un PDF real sin guardarlo. Lanza ValueError con el motivo."""
    if not (archivo and archivo.filename):
        raise ValueError("Debe adjuntar un archivo PDF.")
    if not archivo.filename.lower().endswith(".pdf"):
        raise ValueError("El archivo debe ser un PDF.")
    if archivo.stream.read(len(CABECERA_PDF)) != CABECERA_PDF:
        raise ValueError("El archivo no es un PDF válido.")
    archivo.stream.seek(0)


def guardar_pdf(archivo):
    """Valida que sea un PDF real y lo guarda en UPLOAD_FOLDER/pdfs.

    Devuelve la ruta relativa (p. ej. 'pdfs/ab12.pdf') que se guarda en la base.
    """
    validar_pdf(archivo)
    carpeta = Path(current_app.config["UPLOAD_FOLDER"]) / "pdfs"
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = f"{secrets.token_hex(16)}.pdf"
    archivo.save(carpeta / nombre)
    return f"pdfs/{nombre}"
