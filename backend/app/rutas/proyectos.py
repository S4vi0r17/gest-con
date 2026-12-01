"""Proyectos que el usuario puede leer, para los filtros y la subida de documentos."""

from fastapi import APIRouter

from ..db import conexion
from ..permisos import proveedor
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
