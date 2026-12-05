import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from flask.cli import with_appcontext


def get_db():
    if "db" not in g:
        ruta = Path(current_app.config["DATABASE"])
        ruta.parent.mkdir(parents=True, exist_ok=True)
        conexion = sqlite3.connect(ruta)
        conexion.row_factory = sqlite3.Row
        conexion.execute("PRAGMA foreign_keys = ON")
        g.db = conexion
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with current_app.open_resource("schema.sql") as archivo:
        db.executescript(archivo.read().decode("utf-8"))
    # Migración: bases creadas antes de agregar debe_cambiar_clave
    columnas = {fila["name"] for fila in db.execute("PRAGMA table_info(usuario)").fetchall()}
    if "debe_cambiar_clave" not in columnas:
        db.execute("ALTER TABLE usuario ADD COLUMN debe_cambiar_clave INTEGER NOT NULL DEFAULT 0")
    db.commit()


@click.command("init-db")
@with_appcontext
def init_db_command():
    """Crea las tablas de la base de datos."""
    init_db()
    click.echo("Base de datos inicializada.")
