"""Ciclo SECI: del vacío de conocimiento al borrador, su edición y su publicación."""

from typing import Annotated

from fastapi import APIRouter, Response
from pydantic import BaseModel, StringConstraints

from .. import vacios
from .auth import Administrador

router = APIRouter(prefix='/api', tags=['ciclo SECI'])


class Destino(BaseModel):
    proyecto: str


class Edicion(BaseModel):
    contenido: Annotated[str, StringConstraints(min_length=1)]


# Sin async: el borrador espera al LLM y la publicación indexa; FastAPI los corre aparte
@router.post('/vacios/{vacio_id}/borrador', status_code=201)
def redactar_borrador(vacio_id: int, datos: Destino, usuario: Administrador, respuesta: Response) -> dict:
    """La IA estructura la pregunta con la plantilla y deja [COMPLETAR: …] donde falta conocimiento."""
    borrador, nuevo = vacios.redactar(vacio_id, datos.proyecto, usuario)
    if not nuevo:
        respuesta.status_code = 200
    return borrador


@router.get('/borradores/{borrador_id}')
def ver_borrador(borrador_id: int, _: Administrador) -> dict:
    """El borrador para abrirlo en el editor."""
    return vacios.obtener(borrador_id)


@router.put('/borradores/{borrador_id}')
def editar_borrador(borrador_id: int, datos: Edicion, usuario: Administrador) -> dict:
    """Guarda lo que completó el ingeniero."""
    return vacios.guardar(borrador_id, datos.contenido, usuario)


@router.post('/borradores/{borrador_id}/publicar', status_code=201)
def publicar_borrador(borrador_id: int, usuario: Administrador) -> dict:
    """Publica e indexa. No se puede mientras queden marcadores [COMPLETAR."""
    return vacios.publicar(borrador_id, usuario)
