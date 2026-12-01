"""Consultas: pregunta → respuesta con fuentes y aviso de acceso restringido, completa o en streaming."""

import json
from typing import Annotated, Literal

from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, StringConstraints

from ..consulta import consultar, flujo, validar_filtros
from ..llm import ErrorLLM
from .auth import Usuario

router = APIRouter(prefix='/api', tags=['consultas'])


class Pregunta(BaseModel):
    pregunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=1000)]
    proyectos: list[str] | None = None
    tipos: list[Literal['guia', 'estado-proyecto', 'referencia', 'glosario', 'otro']] | None = None
    idiomas: list[Literal['es', 'en']] | None = None
    # estado-proyecto: CU3, resume los informes de estado del proyecto, del más reciente al más antiguo
    modo: Literal['normal', 'estado-proyecto'] = 'normal'


def _evento(nombre: str, datos: dict) -> str:
    return f'event: {nombre}\ndata: {json.dumps(datos, ensure_ascii=False)}\n\n'


def _filtros(datos: Pregunta) -> dict:
    return datos.model_dump(exclude={'pregunta'})


@router.post('/consultas')
def crear_consulta(datos: Pregunta, usuario: Usuario) -> dict:
    """Responde solo con documentos que el usuario puede leer, verificados en esta misma consulta."""
    return consultar(usuario, datos.pregunta, **_filtros(datos))


@router.post('/consultas/stream')
def crear_consulta_en_flujo(datos: Pregunta, usuario: Usuario) -> StreamingResponse:
    """La misma consulta en Server-Sent Events: meta, aviso, token y final. Un fallo llega como `error`."""
    validar_filtros(usuario, datos.proyectos)

    def eventos():
        try:
            for evento, contenido in flujo(usuario, datos.pregunta, **_filtros(datos)):
                yield _evento(evento, jsonable_encoder(contenido))
        except ErrorLLM as error:
            yield _evento('error', {'detail': str(error)})

    return StreamingResponse(eventos(), media_type='text/event-stream', headers={'Cache-Control': 'no-cache'})
