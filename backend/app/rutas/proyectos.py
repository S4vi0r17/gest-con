"""Proyectos que el usuario puede leer, para los filtros y la subida, y su ruta de lectura (CU4)."""

from typing import Literal

from fastapi import APIRouter, HTTPException

from .. import auditoria, ruta_lectura
from ..db import conexion
from ..permisos import SinPermiso, proveedor, registrar_usuario
from .auth import Usuario

router = APIRouter(prefix='/api', tags=['proyectos'])


@router.get('/proyectos')
def proyectos(usuario: Usuario) -> list[dict]:
    """Solo los autorizados hoy, con cuántos documentos vigentes tiene cada uno."""
    with conexion() as con:
        return con.execute(
            """SELECT p.ruta, p.nombre, count(d.id) FILTER (WHERE d.estado = 'vigente') AS documentos
               FROM proyecto p LEFT JOIN documento d ON d.proyecto_id = p.id
               WHERE p.ruta = ANY(%s) GROUP BY p.id ORDER BY p.nombre""",
            [proveedor.proyectos_autorizados(usuario)],
        ).fetchall()


# Sin async: la justificación espera al LLM y FastAPI lo corre aparte
@router.get('/proyectos/{proyecto}/ruta-lectura')
def ruta_de_lectura(proyecto: str, usuario: Usuario, idioma: Literal['es', 'en'] = 'es') -> dict:
    """Qué leer primero para empezar en un proyecto, de la introducción a la referencia, con el porqué."""
    if proyecto not in proveedor.proyectos_autorizados(usuario):
        raise SinPermiso(proyecto)
    with conexion() as con:
        ruta = ruta_lectura.armar(con, proyecto, idioma)
        if ruta is None:
            raise HTTPException(404, 'Ese proyecto todavía no está indexado.')
        auditoria.registrar(
            con, 'ruta-lectura', registrar_usuario(con, usuario), detalle={'proyecto': proyecto}
        )
    return ruta
