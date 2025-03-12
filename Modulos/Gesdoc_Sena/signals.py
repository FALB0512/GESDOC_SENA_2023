from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .models import DocumentoRecibido, OtrosRadicados

@receiver(post_save, sender=DocumentoRecibido)
def enviar_correo_documento_recibido(sender, instance, created, **kwargs):
    if created:
        send_mail(
            'Notificación de Nuevo Documento Recibido Asignado',
            f'Estimado/a {instance.nombre_destinatario.get_full_name()},\n\n'
            f'Se le ha asignado un nuevo documento con el número de radicado: {instance.numero_radicado}. '
            f'Le recomendamos revisar los detalles del documento a la mayor brevedad posible.\n\n'
            f'Prioridad: {instance.prioridad}.\n\n'
            f'Para cualquier pregunta o asistencia adicional, por favor, comuníquese con la oficina correspondiente.\n\n'
            f'Atentamente,\n'
            f'Equipo GESDOC_SENA\n\n'
            f'Nota: Este es un mensaje automático. Por favor, no responda a este correo.',
            'gesdoc_sena@hotmail.com',
            [instance.correo_funcionario_destinatario],
            fail_silently=False,
        )

@receiver(post_save, sender=OtrosRadicados)
def enviar_correo_otros_radicados(sender, instance, created, **kwargs):
    if created:
        send_mail(
            'Notificación de Nuevo Documento en Otros Radicados',
            f'Estimado/a {instance.nombre_funcionario_destino.get_full_name()},\n\n'
            f'Nos complace informarle que se ha registrado un nuevo documento en la sección de Otros Radicados con el número de radicado: {instance.numero_radicado}. '
            f'Por favor, revise los detalles del documento a la brevedad.\n\n'
            f'Prioridad: {instance.prioridad}.\n\n'
            f'Para cualquier consulta adicional, no dude en contactar a la oficina correspondiente.\n\n'
            f'Atentamente,\n'
            f'Equipo GESDOC_SENA\n\n'
            f'Nota: Este es un mensaje automático. Por favor, no responda a este correo.',
            'gesdoc_sena@hotmail.com',
            [instance.correo_funcionario_destinatario],
            fail_silently=False,
        )
