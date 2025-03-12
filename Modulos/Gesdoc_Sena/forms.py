from django import forms
from .models import DocumentoRecibido, DocumentoEnviado, OtrosRadicados
from datetime import date


class DocumentoRecibidoForm(forms.ModelForm):
    class Meta:
        model = DocumentoRecibido
        exclude = ['numero_radicado']

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance

class DocumentoEnviadoForm(forms.ModelForm):
    class Meta:
        model = DocumentoEnviado
        exclude = ['numero_radicado']

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance

class OtrosRadicadosForm(forms.ModelForm):
    class Meta:
        model = OtrosRadicados
        exclude = ['numero_radicado']

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance
