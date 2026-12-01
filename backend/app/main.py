"""API del asistente de conocimiento para IT Delivery."""

from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from . import embeddings
from .config import config
from .db import conexion
from .llm import ErrorLLM
from .permisos import SinPermiso
from .rutas import admin, auth, consultas, documentos, proyectos, respuestas, vacios


@asynccontextmanager
async def arranque(_: FastAPI):
    # Carga BGE-M3 al arrancar: si no, la primera pregunta tarda unos segundos más
    embeddings.vectorizar(['precarga'])
    yield


app = FastAPI(
    lifespan=arranque,
    title='Asistente de conocimiento para IT Delivery',
    description='Prototipo RAG: responde con la documentación que cada persona puede leer, con sus fuentes.',
    version='0.1.0',
)
for modulo in (auth, consultas, respuestas, documentos, proyectos, vacios, admin):
    app.include_router(modulo.router)


@app.exception_handler(SinPermiso)
def sin_permiso(_: Request, error: SinPermiso) -> JSONResponse:
    return JSONResponse({'detail': f'No tienes acceso al proyecto {error}.'}, status_code=403)


@app.exception_handler(ErrorLLM)
def llm_caido(_: Request, error: ErrorLLM) -> JSONResponse:
    return JSONResponse({'detail': str(error)}, status_code=503)


@app.exception_handler(psycopg.OperationalError)
def base_caida(_: Request, __: psycopg.OperationalError) -> JSONResponse:
    return JSONResponse({'detail': 'La base de datos no responde. Intenta de nuevo en unos segundos.'}, 503)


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
