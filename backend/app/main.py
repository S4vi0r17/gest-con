"""API del asistente de conocimiento para IT Delivery."""

from fastapi import FastAPI

from .config import config
from .db import conexion

app = FastAPI(
    title='Asistente de conocimiento para IT Delivery',
    description='Prototipo RAG del Entregable 6. Gestión del Conocimiento, UNMSM FISI, Grupo 01.',
    version='0.1.0',
)


@app.get('/api/salud', tags=['sistema'])
def salud():
    """Comprueba que la API llega a PostgreSQL y a pgvector."""
    with conexion() as con:
        postgres = con.execute('SHOW server_version').fetchone()['server_version']
        pgvector = con.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'").fetchone()
        tablas = con.execute(
            "SELECT count(*) AS n FROM information_schema.tables WHERE table_schema = 'public'"
        ).fetchone()['n']

    return {
        'estado': 'ok',
        'postgres': postgres,
        'pgvector': pgvector['extversion'] if pgvector else None,
        'tablas': tablas,
        'modelo_llm': config().llm_model,
        'modelo_embeddings': config().embed_model,
    }
