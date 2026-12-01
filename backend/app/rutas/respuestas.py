"""Valoración de respuestas de 1 a 5 (RF5). No reentrena nada: prioriza revisiones y revela vacíos."""

from typing import Annotated

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .. import auditoria
from ..db import conexion
from ..permisos import registrar_usuario
from .auth import Usuario

router = APIRouter(prefix='/api', tags=['retroalimentación'])


class Valoracion(BaseModel):
    puntaje: Annotated[int, Field(ge=1, le=5)]
    comentario: Annotated[str | None, Field(max_length=500)] = None


@router.post('/respuestas/{respuesta_id}/valoracion')
def valorar(respuesta_id: int, datos: Valoracion, usuario: Usuario) -> dict:
    """Cada usuario valora sus propias respuestas. Valorar de nuevo reemplaza el puntaje."""
    with conexion() as con:
        usuario_id = registrar_usuario(con, usuario)
        propia = con.execute(
            """SELECT r.id FROM respuesta r JOIN consulta c ON c.id = r.consulta_id
               WHERE r.id = %s AND c.usuario_id = %s""",
            [respuesta_id, usuario_id],
        ).fetchone()
        if not propia:
            raise HTTPException(404, 'No se encontró esa respuesta.')
        con.execute(
            """INSERT INTO valoracion (respuesta_id, usuario_id, puntaje, comentario) VALUES (%s, %s, %s, %s)
               ON CONFLICT (respuesta_id, usuario_id) DO UPDATE SET puntaje = EXCLUDED.puntaje,
                   comentario = EXCLUDED.comentario, creado_en = now()""",
            [respuesta_id, usuario_id, datos.puntaje, datos.comentario],
        )
        auditoria.registrar(con, 'valoracion', usuario_id, detalle={'respuesta_id': respuesta_id})
    return {'puntaje': datos.puntaje}
