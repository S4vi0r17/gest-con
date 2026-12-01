"""Escribir en el corpus como un push a GitLab: archivo, historial y reindexado, en ese orden."""

import re
import threading
import unicodedata

from . import gitlab_simulado
from .config import config
from .indexacion import reindexar

TAMANO_MAXIMO = 512 * 1024

# Una escritura a la vez: el archivo, el historial y el reindexado van juntos
_escribiendo = threading.Lock()


class YaExiste(Exception):
    """Ya hay un documento con ese nombre en el proyecto."""


def nombre_de_archivo(titulo: str) -> str:
    """Minúsculas, sin tildes ni espacios: «Guía de Kafka.md» pasa a «guia-de-kafka.md»."""
    sin_tildes = unicodedata.normalize('NFKD', titulo).encode('ascii', 'ignore').decode()
    base = re.sub(r'[^a-z0-9]+', '-', sin_tildes.lower().removesuffix('.md')).strip('-')
    return f'{base or "documento"}.md'


def guardar(proyecto: str, nombre: str, texto: str, usuario: str, origen: str, reemplazar: bool) -> dict:
    """Guarda el markdown, anota quién lo cambió y reindexa. Devuelve si es nuevo y el resumen."""
    with _escribiendo:
        destino = config().corpus_dir / proyecto / nombre
        nuevo = not destino.exists()
        if not nuevo and not reemplazar:
            raise YaExiste(f'{proyecto}/{nombre}')
        destino.write_text(texto, encoding='utf-8')
        gitlab_simulado.registrar_cambio(f'{proyecto}/{nombre}', usuario)
        return {'nuevo': nuevo, 'resumen': reindexar(origen=origen)}
