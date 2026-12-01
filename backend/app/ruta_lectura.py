"""Ruta de lectura de un proyecto (CU4): el orden lo fija una regla y el LLM solo justifica cada paso."""

import re

from . import generacion, gitlab_simulado
from .llm import ErrorLLM

# Introducción → procedimientos → referencia → estado actual (diseño, IA)
ORDEN_TIPO = {'guia': 1, 'referencia': 2, 'otro': 3, 'estado-proyecto': 4, 'glosario': 5}
INTRODUCCION = 'readme.md'
LARGO_INICIO = 200


def armar(con, proyecto: str, idioma: str) -> dict | None:
    """Documentos vigentes en orden de lectura, con su justificación. None si el proyecto no existe."""
    datos = con.execute('SELECT id, nombre FROM proyecto WHERE ruta = %s', [proyecto]).fetchone()
    if not datos:
        return None
    documentos = _ordenados(
        con.execute(
            """SELECT d.id, d.ruta, d.titulo, d.tipo, d.fecha_modificacion,
                   (SELECT count(*) FROM cita c WHERE c.documento_id = d.id) AS citas,
                   (SELECT left(f.texto, %s) FROM fragmento f WHERE f.documento_id = d.id
                    ORDER BY f.orden LIMIT 1) AS inicio
               FROM documento d WHERE d.proyecto_id = %s AND d.estado = 'vigente'""",
            [LARGO_INICIO, datos['id']],
        ).fetchall()
    )

    justificaciones, justificada = {}, False
    if documentos:
        try:
            texto = generacion.justificar_ruta(datos['nombre'], idioma, documentos)
            justificaciones = {
                int(numero): frase for numero, frase in re.findall(r'^\s*(\d+)\.\s+(.+)$', texto, re.M)
            }
            justificada = True
        except ErrorLLM:
            pass  # la ruta sirve igual sin justificaciones

    return {
        'proyecto': proyecto,
        'nombre': datos['nombre'],
        'justificada': justificada,
        'documentos': [
            {
                'paso': paso,
                'documento_id': documento['id'],
                'ruta': documento['ruta'],
                'titulo': documento['titulo'],
                'tipo': documento['tipo'],
                'fecha_modificacion': documento['fecha_modificacion'],
                'citas': documento['citas'],
                'enlace': gitlab_simulado.enlace(proyecto, documento['ruta']),
                'justificacion': justificaciones.get(paso),
            }
            for paso, documento in enumerate(documentos, start=1)
        ],
    }


def _ordenados(documentos: list[dict]) -> list[dict]:
    """README primero; después por tipo y, dentro de cada tipo, lo más citado. Del estado, solo el último."""
    estados = [d for d in documentos if d['tipo'] == 'estado-proyecto']
    ultimo = max(estados, key=lambda d: d['fecha_modificacion'], default=None)
    elegidos = [d for d in documentos if d['tipo'] != 'estado-proyecto' or d is ultimo]
    return sorted(elegidos, key=lambda d: (_grupo(d), -d['citas'], d['titulo']))


def _grupo(documento: dict) -> int:
    if documento['ruta'].lower() == INTRODUCCION:
        return 0
    return ORDEN_TIPO.get(documento['tipo'] or 'otro', ORDEN_TIPO['otro'])
