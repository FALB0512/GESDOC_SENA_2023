import smtplib
import ssl
from email.message import EmailMessage

from flask import current_app

FIRMA = "Atentamente,\nEquipo GESDOC_SENA\n\n"
NOTA = "Nota: Este es un mensaje automático. Por favor, no responda a este correo."


def _enviar(destinatario, asunto, cuerpo):
    cfg = current_app.config
    if not cfg["SMTP_HOST"]:
        current_app.logger.warning("SMTP no configurado; correo a %s no enviado.", destinatario)
        return

    mensaje = EmailMessage()
    mensaje["Subject"] = asunto
    mensaje["From"] = cfg["SMTP_REMITENTE"] or cfg["SMTP_USUARIO"]
    mensaje["To"] = destinatario
    mensaje.set_content(cuerpo)

    try:
        with smtplib.SMTP(cfg["SMTP_HOST"], cfg["SMTP_PORT"], timeout=15) as servidor:
            servidor.starttls(context=ssl.create_default_context())
            if cfg["SMTP_USUARIO"]:
                servidor.login(cfg["SMTP_USUARIO"], cfg["SMTP_CLAVE"])
            servidor.send_message(mensaje)
    except (smtplib.SMTPException, OSError):
        # El documento ya está guardado; solo se registra el fallo del correo.
        current_app.logger.exception("No se pudo enviar el correo a %s.", destinatario)


def notificar_recibido(nombre_funcionario, correo, numero_radicado, prioridad):
    cuerpo = (
        f"Estimado/a {nombre_funcionario},\n\n"
        f"Se le ha asignado un nuevo documento con el número de radicado: {numero_radicado}. "
        "Le recomendamos revisar los detalles del documento a la mayor brevedad posible.\n\n"
        f"Prioridad: {prioridad}.\n\n"
        "Para cualquier pregunta o asistencia adicional, por favor, comuníquese con la oficina correspondiente.\n\n"
        f"{FIRMA}{NOTA}"
    )
    _enviar(correo, "Notificación de Nuevo Documento Recibido Asignado", cuerpo)


def notificar_otros(nombre_funcionario, correo, numero_radicado, prioridad):
    cuerpo = (
        f"Estimado/a {nombre_funcionario},\n\n"
        "Nos complace informarle que se ha registrado un nuevo documento en la sección de "
        f"Otros Recibidos con el número de radicado: {numero_radicado}. "
        "Por favor, revise los detalles del documento a la brevedad.\n\n"
        f"Prioridad: {prioridad}.\n\n"
        "Para cualquier consulta adicional, no dude en contactar a la oficina correspondiente.\n\n"
        f"{FIRMA}{NOTA}"
    )
    _enviar(correo, "Notificación de Nuevo Documento en Otros Recibidos", cuerpo)
