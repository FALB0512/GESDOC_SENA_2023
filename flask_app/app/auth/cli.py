import sqlite3

import click
from flask.cli import with_appcontext

from ..modelos import usuarios


@click.command("crear-admin")
@click.option("--usuario", prompt="Usuario", help="Nombre de usuario del administrador.")
@click.option("--clave", prompt=True, hide_input=True, confirmation_prompt=True)
@with_appcontext
def crear_admin(usuario, clave):
    """Crea un usuario administrador."""
    try:
        usuarios.crear(usuario, clave, perfil=usuarios.ADMINISTRADOR)
    except ValueError as error:
        raise click.ClickException(str(error))
    except sqlite3.IntegrityError:
        raise click.ClickException("Ese usuario ya existe.")
    click.echo(f"Administrador '{usuario}' creado.")
