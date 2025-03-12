from django.db import models
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.core.mail import send_mail, BadHeaderError
from django.http import HttpResponse
import logging
from django.core.exceptions import ValidationError
from datetime import date

class Ciudad(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name_plural = 'Ciudades'

class Dependencia(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

class TipoDocumento(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre

def generate_radicado_number(prefix, model):
    current_year = date.today().year
    radicado, created = NumeroRadicado.objects.get_or_create(prefijo=prefix)

    # Incrementa y obtiene el siguiente número de radicado
    new_number = radicado.incrementar_numero()

    return f'{prefix}-{current_year}-{str(new_number).zfill(4)}'


class NumeroRadicado(models.Model):
    prefijo = models.CharField(max_length=10, unique=True)
    ultimo_numero = models.IntegerField(default=0)

    def incrementar_numero(self):
        self.ultimo_numero += 1
        self.save()
        return self.ultimo_numero

    def __str__(self):
        return f'{self.prefijo} - {self.ultimo_numero}'
    
#Se implementa las prioridades de los documentos 
PRIORIDAD_CHOICES = [
    ('Alta', 'Alta'),
    ('Media', 'Media'),
    ('Baja', 'Baja'),
]


class DocumentoRecibido(models.Model):
    id = models.AutoField(primary_key=True)
    numero_radicado = models.CharField(max_length=20, unique=True, blank=True)
    fecha_recibido_documento = models.DateField(auto_now_add=True)
    nombre_entidad_persona = models.CharField(max_length=255)
    asunto = models.CharField(max_length=100)
    tipo_documento = models.ForeignKey(TipoDocumento, on_delete=models.SET_NULL, null=True)
    radicado_origen = models.CharField(max_length=20)
    contenido = models.TextField()
    fecha_creacion_documento = models.DateField()
    anexos = models.IntegerField()
    ciudad = models.ForeignKey(Ciudad, on_delete=models.SET_NULL, null=True)
    dependencia = models.ForeignKey(Dependencia, on_delete=models.SET_NULL, null=True)
    nombre_destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documentos_recibidos_asignados')
    prioridad = models.CharField(max_length=5, choices=PRIORIDAD_CHOICES, default='Media')  # Nuevo campo de prioridad
    archivo_pdf = models.FileField(upload_to='pdfs/')
    correo_funcionario_destinatario = models.EmailField()
    observaciones = models.TextField(blank=True, null=True)
    respuesta_radicado = models.ForeignKey('DocumentoEnviado', on_delete=models.SET_NULL, null=True, blank=True, related_name='respuestas_recibidas')

    def save(self, *args, **kwargs):
        if not self.numero_radicado:
            self.numero_radicado = generate_radicado_number('1', DocumentoRecibido)
        super().save(*args, **kwargs)

        if self.respuesta_radicado:
            archivo = Archivo(
                numero_radicado=self.numero_radicado,
                fecha_recibido_documento=self.fecha_recibido_documento,
                nombre_entidad_persona=self.nombre_entidad_persona,
                asunto=self.asunto,
                tipo_documento=self.tipo_documento,
                radicado_origen=self.radicado_origen,
                contenido=self.contenido,
                fecha_creacion_documento=self.fecha_creacion_documento,
                anexos=self.anexos,
                ciudad=self.ciudad,
                dependencia=self.dependencia,
                nombre_destinatario=self.nombre_destinatario,
                prioridad=self.prioridad,  
                archivo_pdf=self.archivo_pdf,
                correo_funcionario_destinatario=self.correo_funcionario_destinatario,
                observaciones=self.observaciones,
                respuesta_radicado=self.respuesta_radicado
            )
            archivo.save()
            self.delete()

    #Para ver el archivo pdf

    def ver_pdf(self):
        if self.archivo_pdf:
            return format_html('<a href="{}" target="_blank">Ver PDF</a>', self.archivo_pdf.url)
        return "No hay PDF"

    ver_pdf.short_description = 'Archivo PDF'

    #Para que los archivos solo sean pdf, muestra un error

    def clean(self):
        super().clean()
        if self.archivo_pdf and not self.archivo_pdf.name.endswith('.pdf'):
            raise ValidationError("El archivo debe ser un PDF.")
        

    def respuesta_radicado_numero(self):
        if self.respuesta_radicado:
            return self.respuesta_radicado.numero_radicado
        return "No hay respuesta"

    respuesta_radicado_numero.short_description = 'Número Radicado de Respuesta'

    def __str__(self):
        return self.numero_radicado

class DocumentoEnviado(models.Model):
    id = models.AutoField(primary_key=True)
    numero_radicado = models.CharField(max_length=20, unique=True, blank=True)
    fecha_radicacion = models.DateField(auto_now_add=True)
    dependencia = models.ForeignKey(Dependencia, on_delete=models.SET_NULL, null=True)
    nombre_remitente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documentos_enviados')
    asunto = models.CharField(max_length=100)
    anexos = models.IntegerField()
    respuesta_radicado = models.ForeignKey(DocumentoRecibido, on_delete=models.SET_NULL, null=True, blank=True, related_name='respuestas_enviadas')
    nombre_destinatario = models.CharField(max_length=255)
    ciudad = models.ForeignKey(Ciudad, on_delete=models.SET_NULL, null=True)
    tipo_documento = models.ForeignKey(TipoDocumento, on_delete=models.SET_NULL, null=True)
    observaciones = models.TextField(blank=True, null=True)
    archivo_pdf = models.FileField(upload_to='pdfs/')

    def save(self, *args, **kwargs):
        if not self.numero_radicado:
            self.numero_radicado = generate_radicado_number('2', DocumentoEnviado)
        super().save(*args, **kwargs)
        if self.respuesta_radicado:
            documento_recibido = self.respuesta_radicado
            documento_recibido.respuesta_radicado = self
            documento_recibido.save()

    def ver_pdf(self):
        if self.archivo_pdf:
            return format_html('<a href="{}" target="_blank">Ver PDF</a>', self.archivo_pdf.url)
        return "No hay PDF"

    ver_pdf.short_description = 'Archivo PDF'

    #Para que los archivos solo sean pdf, muestra un error

    def clean(self):
        super().clean()
        if self.archivo_pdf and not self.archivo_pdf.name.endswith('.pdf'):
            raise ValidationError("El archivo debe ser un PDF.")

    def respuesta_radicado_numero(self):
        if self.respuesta_radicado:
            return self.respuesta_radicado.numero_radicado
        return "No hay respuesta"

    respuesta_radicado_numero.short_description = 'Número Radicado de Respuesta'

    def __str__(self):
        return self.numero_radicado

class OtrosRadicados(models.Model):
    id = models.AutoField(primary_key=True)
    numero_radicado = models.CharField(max_length=20, unique=True, blank=True)
    fecha_recibido = models.DateField(auto_now_add=True)
    nombre_remitente = models.CharField(max_length=255)
    nombre_funcionario_destino = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otros_radicados')
    radicado_origen = models.CharField(max_length=20)
    tipo_documento = models.ForeignKey(TipoDocumento, on_delete=models.SET_NULL, null=True)
    prioridad = models.CharField(max_length=5, choices=PRIORIDAD_CHOICES, default='Media')  # Nuevo campo de prioridad
    ciudad = models.ForeignKey(Ciudad, on_delete=models.SET_NULL, null=True)
    anexos = models.IntegerField()
    dependencia = models.ForeignKey(Dependencia, on_delete=models.SET_NULL, null=True)
    archivo_pdf = models.FileField(upload_to='pdfs/')
    correo_funcionario_destinatario = models.EmailField()

    def save(self, *args, **kwargs):
        if not self.numero_radicado:
            self.numero_radicado = generate_radicado_number('3', OtrosRadicados)
        super().save(*args, **kwargs)

    def ver_pdf(self):
        if self.archivo_pdf:
            return format_html('<a href="{}" target="_blank">Ver PDF</a>', self.archivo_pdf.url)
        return "No hay PDF"

    ver_pdf.short_description = 'Archivo PDF'

    def clean(self):
        super().clean()
        if self.archivo_pdf and not self.archivo_pdf.name.endswith('.pdf'):
            raise ValidationError("El archivo debe ser un PDF.")

    def __str__(self):
        return self.radicado_origen

    class Meta:
        verbose_name = 'Otro radicado'
        verbose_name_plural = 'Otros radicados'

class Archivo(models.Model):
    id = models.AutoField(primary_key=True)
    numero_radicado = models.CharField(max_length=20, unique=True)
    fecha_recibido_documento = models.DateField()
    nombre_entidad_persona = models.CharField(max_length=255)
    asunto = models.CharField(max_length=100)
    tipo_documento = models.ForeignKey(TipoDocumento, on_delete=models.SET_NULL, null=True)
    radicado_origen = models.CharField(max_length=20)
    contenido = models.TextField()
    fecha_creacion_documento = models.DateField()
    anexos = models.IntegerField()
    ciudad = models.ForeignKey(Ciudad, on_delete=models.SET_NULL, null=True)
    dependencia = models.ForeignKey(Dependencia, on_delete=models.SET_NULL, null=True)
    nombre_destinatario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='archivos_asignados')
    prioridad = models.CharField(max_length=5, choices=PRIORIDAD_CHOICES, default='Media')  # Nuevo campo de prioridad
    archivo_pdf = models.FileField(upload_to='pdfs/')
    correo_funcionario_destinatario = models.EmailField()
    observaciones = models.TextField(blank=True, null=True)
    respuesta_radicado = models.ForeignKey('DocumentoEnviado', on_delete=models.SET_NULL, null=True, blank=True, related_name='respuestas_archivadas')

    def ver_pdf(self):
        if self.archivo_pdf:
            return format_html('<a href="{}" target="_blank">Ver PDF</a>', self.archivo_pdf.url)
        return "No hay PDF"

    ver_pdf.short_description = 'Archivo PDF'

    def respuesta_radicado_numero(self):
        if self.respuesta_radicado:
            return self.respuesta_radicado.numero_radicado
        return "No hay respuesta"

    respuesta_radicado_numero.short_description = 'Número Radicado de Respuesta'

    def __str__(self):
        return self.numero_radicado

