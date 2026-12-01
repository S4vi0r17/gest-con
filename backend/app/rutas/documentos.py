"""Documentos: subir un markdown (RF1) y reportarlo como desactualizado (RF5)."""

import re
import threading
import unicodedata
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from .. import auditoria, gitlab_simulado
from ..config import config
from ..db import conexion
from ..indexacion import leer_encabezado, reindexar
from ..permisos import proveedor, registrar_usuario
from .auth import Usuario

router = APIRouter(prefix='/api', tags=['documentos'])

TAMANO_MAXIMO = 512 * 1024
# Una subida a la vez: escribir el archivo, anotar el historial y reindexar van juntos
_subiendo = threading.Lock()


class Reporte(BaseModel):
    motivo: Annotated[str | None, Field(max_length=500)] = None


def nombre_de_archivo(original: str) -> str:
    """Minúsculas, sin tildes ni espacios: «Guía de Kafka.md» pasa a «guia-de-kafka.md»."""
    sin_tildes = unicodedata.normalize('NFKD', original).encode('ascii', 'ignore').decode()
    base = re.sub(r'[^a-z0-9]+', '-', sin_tildes.lower().removesuffix('.md')).strip('-')
    return f'{base or "documento"}.md'


# Sin async: indexar es trabajo pesado y FastAPI lo corre aparte, sin frenar al resto de la API
@router.post('/documentos', status_code=201)
def subir(proyecto: Annotated[str, Form()], archivo: UploadFile, usuario: Usuario) -> dict:
    """Guarda el markdown en el proyecto, como un push a GitLab, y lo indexa. Si ya existe, lo reemplaza."""
    if proyecto not in proveedor.proyectos_autorizados(usuario):
        raise HTTPException(403, f'No tienes acceso al proyecto {proyecto}.')
    if not (archivo.filename or '').lower().endswith('.md'):
        raise HTTPException(400, 'Solo se aceptan archivos markdown (.md).')
    contenido = archivo.file.read(TAMANO_MAXIMO + 1)
    if len(contenido) > TAMANO_MAXIMO:
        raise HTTPException(413, 'El archivo pasa de 512 KB.')
    try:
        texto = contenido.decode('utf-8')
        leer_encabezado(texto)
    except (UnicodeDecodeError, ValueError) as error:
        raise HTTPException(
            400, 'El archivo no es un markdown UTF-8 válido o su encabezado YAML tiene errores.'
        ) from error

    nombre = nombre_de_archivo(archivo.filename)
    with _subiendo:
        destino = config().corpus_dir / proyecto / nombre
        nuevo = not destino.exists()
        destino.write_text(texto, encoding='utf-8')
        gitlab_simulado.registrar_cambio(f'{proyecto}/{nombre}', usuario)
        resumen = reindexar(origen='subida')

    with conexion() as con:
        documento = con.execute(
            """SELECT d.id, d.estado, count(DISTINCT f.id) AS fragmentos, count(DISTINCT h.id) AS hallazgos
               FROM documento d JOIN proyecto p ON p.id = d.proyecto_id
               LEFT JOIN fragmento f ON f.documento_id = d.id
               LEFT JOIN hallazgo_secreto h ON h.documento_id = d.id
               WHERE p.ruta = %s AND d.ruta = %s GROUP BY d.id""",
            [proyecto, nombre],
        ).fetchone()
        usuario_id = registrar_usuario(con, usuario)
        auditoria.registrar(
            con, 'subida', usuario_id, detalle={'documento': f'{proyecto}/{nombre}', 'nuevo': nuevo}
        )

    return {
        'documento_id': documento['id'],
        'proyecto': proyecto,
        'ruta': nombre,
        'nuevo': nuevo,
        'estado': documento['estado'],
        'fragmentos': documento['fragmentos'],
        'hallazgos': documento['hallazgos'],
        'documentos_cambiados': resumen['documentos_cambiados'],
    }


@router.post('/documentos/{documento_id}/reportes', status_code=201)
def reportar(documento_id: int, datos: Reporte, usuario: Usuario) -> dict:
    """Marca un documento como desactualizado. Lo atiende su responsable desde el panel."""
    with conexion() as con:
        documento = con.execute(
            'SELECT p.ruta FROM documento d JOIN proyecto p ON p.id = d.proyecto_id WHERE d.id = %s',
            [documento_id],
        ).fetchone()
        if not documento or documento['ruta'] not in proveedor.proyectos_autorizados(usuario):
            raise HTTPException(404, 'No se encontró ese documento.')
        usuario_id = registrar_usuario(con, usuario)
        reporte_id = con.execute(
            """INSERT INTO reporte_obsoleto (documento_id, usuario_id, motivo)
               VALUES (%s, %s, %s) RETURNING id""",
            [documento_id, usuario_id, datos.motivo],
        ).fetchone()['id']
        auditoria.registrar(con, 'reporte', usuario_id, detalle={'documento_id': documento_id})
    return {'reporte_id': reporte_id}
