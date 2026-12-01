"""GitLab simulado: lee corpus/gitlab.yaml en cada llamada, sin caché (D7)."""

from pathlib import Path

import yaml

from .config import config

SECCIONES = ('proyectos', 'usuarios', 'historial')


def leer(corpus: Path | None = None) -> dict:
    """Proyectos, usuarios con sus permisos e historial de cada documento."""
    archivo = (corpus or config().corpus_dir) / 'gitlab.yaml'
    datos = yaml.safe_load(archivo.read_text(encoding='utf-8')) or {}
    faltan = [seccion for seccion in SECCIONES if not isinstance(datos.get(seccion), dict)]
    if faltan:
        raise ValueError(f'{archivo}: faltan las secciones {", ".join(faltan)}')
    return datos
