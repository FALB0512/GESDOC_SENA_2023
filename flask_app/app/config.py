import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.environ.get("GESDOC_SECRET_KEY", "cambiar-en-produccion")
    DATABASE = os.environ.get("GESDOC_DB", str(BASE_DIR / "data" / "gesdoc.db"))
    UPLOAD_FOLDER = os.environ.get("GESDOC_UPLOADS", str(BASE_DIR / "uploads"))
    SESSION_LIFETIME_MINUTES = 15
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_HTTPONLY = True
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024  # 20 MB por petición
    # Correo saliente: configurar por variables de entorno (sin credenciales en el código)
    SMTP_HOST = os.environ.get("GESDOC_SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("GESDOC_SMTP_PORT", "587"))
    SMTP_USUARIO = os.environ.get("GESDOC_SMTP_USUARIO", "")
    SMTP_CLAVE = os.environ.get("GESDOC_SMTP_CLAVE", "")
    SMTP_REMITENTE = os.environ.get("GESDOC_SMTP_REMITENTE", "")
