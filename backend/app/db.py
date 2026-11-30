"""Conexión a PostgreSQL + pgvector."""

from contextlib import contextmanager
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row

from .config import config

ESQUEMA = Path(__file__).with_name('schema.sql')


@contextmanager
def conexion():
    """Filas como dict y vectores como numpy. Hace commit al salir sin error."""
    with psycopg.connect(config().db_url, row_factory=dict_row) as con:
        register_vector(con)
        yield con


def inicializar_esquema() -> None:
    """Crea la extensión y las tablas. Se puede correr varias veces."""
    sql = ESQUEMA.read_text(encoding='utf-8').replace('__EMBED_DIM__', str(config().embed_dim))
    # Sin register_vector: la extensión todavía puede no existir
    with psycopg.connect(config().db_url, autocommit=True) as con:
        con.execute(sql)
