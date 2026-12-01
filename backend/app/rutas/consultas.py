"""Consultas: pregunta → respuesta con fuentes y aviso de acceso restringido."""

from typing import Annotated

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, StringConstraints

from ..consulta import SinPermiso, consultar
from .auth import Usuario

router = APIRouter(prefix='/api', tags=['consultas'])


class Pregunta(BaseModel):
    pregunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=1000)]
    proyecto: str | None = None


@router.post('/consultas')
def crear_consulta(datos: Pregunta, usuario: Usuario) -> dict:
    """Responde solo con documentos que el usuario puede leer, verificados en esta misma consulta."""
    try:
        return consultar(usuario, datos.pregunta, datos.proyecto)
    except SinPermiso as error:
        raise HTTPException(403, f'No tienes acceso al proyecto {error}.') from error
