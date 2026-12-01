"""Panel del administrador (RF10): estado de indexación, hallazgos, reportes, métricas y vacíos."""

from fastapi import APIRouter

from .. import admin, auditoria, vacios
from ..db import conexion
from ..indexacion import reindexar
from ..permisos import registrar_usuario
from .auth import Administrador

router = APIRouter(prefix='/api/admin', tags=['panel'])


@router.get('/estado')
def estado(_: Administrador) -> dict:
    """Las últimas indexaciones y los documentos y fragmentos de cada proyecto."""
    with conexion() as con:
        return admin.estado(con)


@router.get('/hallazgos')
def hallazgos(_: Administrador) -> list[dict]:
    """Secretos encontrados al indexar, ya enmascarados, con el líder al que se avisó."""
    with conexion() as con:
        return admin.hallazgos(con)


@router.get('/reportes')
def reportes(_: Administrador) -> list[dict]:
    """Documentos reportados como desactualizados."""
    with conexion() as con:
        return admin.reportes(con)


@router.get('/metricas')
def metricas(_: Administrador) -> dict:
    """Indicadores de calidad y tiempo, en total y por idioma."""
    with conexion() as con:
        return admin.metricas(con)


@router.get('/sin-evidencia')
def sin_evidencia(_: Administrador) -> list[dict]:
    """Vacíos de conocimiento: preguntas sin evidencia agrupadas por texto (ciclo SECI)."""
    with conexion() as con:
        return vacios.listar(con)


# Sin async: indexar es trabajo pesado y FastAPI lo corre aparte
@router.post('/reindexar')
def reindexar_corpus(usuario: Administrador) -> dict:
    """Sincroniza la base con el corpus. Solo reprocesa lo que cambió."""
    resumen = reindexar(origen='manual')
    with conexion() as con:
        auditoria.registrar(con, 'reindexado', registrar_usuario(con, usuario), detalle=resumen)
    return resumen
