"""GitLab simulado: lee corpus/gitlab.yaml en cada llamada, sin caché (D7)."""

import re
from datetime import date
from pathlib import Path

import yaml

from .config import config

SECCIONES = ('proyectos', 'usuarios', 'historial')


class _Escritor(yaml.SafeDumper):
    """Escribe como está el archivo a mano: listas en línea, el resto en bloques y sin anclas `&id`."""

    def ignore_aliases(self, data) -> bool:
        return True


_Escritor.add_representer(
    list, lambda escritor, lista: escritor.represent_sequence('tag:yaml.org,2002:seq', lista, flow_style=True)
)


def leer(corpus: Path | None = None) -> dict:
    """Proyectos, usuarios con sus permisos e historial de cada documento."""
    archivo = (corpus or config().corpus_dir) / 'gitlab.yaml'
    datos = yaml.safe_load(archivo.read_text(encoding='utf-8')) or {}
    faltan = [seccion for seccion in SECCIONES if not isinstance(datos.get(seccion), dict)]
    if faltan:
        raise ValueError(f'{archivo}: faltan las secciones {", ".join(faltan)}')
    return datos


def registrar_cambio(ruta: str, usuario: str, corpus: Path | None = None) -> None:
    """Anota en el historial quién cambió un documento y cuándo, como haría un commit en GitLab."""
    archivo = (corpus or config().corpus_dir) / 'gitlab.yaml'
    texto = archivo.read_text(encoding='utf-8')
    datos = leer(corpus)
    hoy = date.today()
    previo = datos['historial'].get(ruta, {'autor_original': usuario, 'fecha_creacion': hoy})
    datos['historial'][ruta] = previo | {'ultimo_editor': usuario, 'fecha_modificacion': hoy}
    comentario = ''.join(linea + '\n' for linea in texto.splitlines() if linea.startswith('#'))
    cuerpo = yaml.dump(datos, Dumper=_Escritor, sort_keys=False, allow_unicode=True, default_flow_style=False)
    cuerpo = re.sub(r'\n(?=\S)', '\n\n', cuerpo)  # una línea en blanco entre secciones
    archivo.write_text(f'{comentario}\n{cuerpo}', encoding='utf-8')


def enlace(proyecto: str, ruta: str) -> str:
    """Dirección del documento en GitLab, para abrirlo desde una fuente o la ruta de lectura."""
    return f'https://gitlab.simulado/{proyecto}/-/blob/main/{ruta}'
