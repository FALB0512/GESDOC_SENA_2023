"""Validaciones de GESDOC: cada campo recibe su propio mensaje de error."""
import re
from datetime import date

PATRON_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
PATRON_USUARIO = re.compile(r"^[A-Za-z0-9._-]{3,30}$")
PATRON_RADICADO = re.compile(r"^(RE|EN|OR)-\d{4}-\d{4}$")
MAXIMO_ID = 2147483647


class ErrorValidacion(ValueError):
    """Lleva un diccionario {campo: mensaje} con todos los errores encontrados."""

    def __init__(self, errores):
        self.errores = errores
        super().__init__(next(iter(errores.values())))


class Validador:
    def __init__(self):
        self.errores = {}

    def error(self, campo, mensaje):
        self.errores.setdefault(campo, mensaje)

    def texto(self, campo, valor, requerido=True, minimo=1, maximo=255):
        valor = (valor or "").strip()
        if not valor:
            if requerido:
                self.error(campo, "Este campo es obligatorio.")
            return None
        if len(valor) < minimo:
            self.error(campo, f"Debe tener al menos {minimo} caracteres.")
        elif len(valor) > maximo:
            self.error(campo, f"No puede superar {maximo} caracteres.")
        return valor

    def correo(self, campo, valor, requerido=True):
        valor = self.texto(campo, valor, requerido, maximo=254)
        if valor and not PATRON_CORREO.match(valor):
            self.error(campo, "Ingrese un correo válido, por ejemplo nombre@dominio.com.")
        return valor

    def fecha(self, campo, valor, requerido=True):
        valor = self.texto(campo, valor, requerido, maximo=10)
        if not valor:
            return None
        try:
            fecha = date.fromisoformat(valor)
        except ValueError:
            self.error(campo, "Ingrese una fecha válida.")
            return None
        if fecha > date.today():
            self.error(campo, "La fecha no puede ser posterior a hoy.")
        return valor

    def entero(self, campo, valor, requerido=False, maximo=9999):
        valor = (valor or "").strip()
        if not valor:
            if requerido:
                self.error(campo, "Este campo es obligatorio.")
            return None
        if not valor.isdigit() or int(valor) > maximo:
            self.error(campo, f"Ingrese un número entero entre 0 y {maximo}.")
            return None
        return int(valor)

    def opcion(self, campo, valor, opciones, requerido=True):
        valor = (valor or "").strip()
        if not valor:
            if requerido:
                self.error(campo, "Seleccione una opción.")
            return None
        if valor not in opciones:
            self.error(campo, "Seleccione una opción válida.")
            return None
        return valor

    def radicado(self, campo, valor, requerido=False):
        valor = (valor or "").strip().upper()
        if not valor:
            if requerido:
                self.error(campo, "Este campo es obligatorio.")
            return None
        if not PATRON_RADICADO.match(valor):
            self.error(campo, "El radicado debe tener el formato RE-2026-0001 (RE, EN u OR).")
            return None
        return valor

    def usuario(self, campo, valor):
        valor = (valor or "").strip()
        if not PATRON_USUARIO.match(valor):
            self.error(campo, "Use de 3 a 30 letras, números, puntos, guiones o guion bajo.")
            return None
        return valor

    def clave(self, campo, valor, usuario=None):
        valor = valor or ""
        if len(valor) < 8:
            self.error(campo, "Debe tener al menos 8 caracteres.")
        elif not (re.search(r"[A-Za-z]", valor) and re.search(r"\d", valor)):
            self.error(campo, "Debe incluir letras y números.")
        elif usuario and valor.lower() == usuario.lower():
            self.error(campo, "No puede ser igual al nombre de usuario.")
        return valor

    def ok(self):
        if self.errores:
            raise ErrorValidacion(self.errores)
