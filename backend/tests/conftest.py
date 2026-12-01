"""Las pruebas usan su propia base, asistente_test, recreada en cada corrida, y embeddings falsos."""

import hashlib
import os
import re
import shutil
from pathlib import Path

import numpy as np
import psycopg
import pytest
import yaml

URL_PRUEBA = re.sub(r'/[^/]+$', '/asistente_test', os.environ['DB_URL'])
os.environ['DB_URL'] = URL_PRUEBA

from app import embeddings  # noqa: E402
from app.config import config  # noqa: E402
from app.db import conexion, inicializar_esquema  # noqa: E402

CORPUS = Path(__file__).resolve().parents[2] / 'corpus'


@pytest.fixture(scope='session', autouse=True)
def base_de_prueba():
    with psycopg.connect(re.sub(r'/[^/]+$', '/postgres', URL_PRUEBA), autocommit=True) as con:
        con.execute('DROP DATABASE IF EXISTS asistente_test WITH (FORCE)')
        con.execute('CREATE DATABASE asistente_test')
    inicializar_esquema()


@pytest.fixture(autouse=True)
def base_limpia():
    with conexion() as con:
        con.execute(
            'TRUNCATE proyecto, usuario, termino_glosario, consulta, evento_auditoria, ejecucion_indexacion '
            'RESTART IDENTITY CASCADE'
        )


def _vector_falso(texto: str) -> np.ndarray:
    semilla = int.from_bytes(hashlib.sha256(texto.encode()).digest()[:4], 'big')
    vector = np.random.default_rng(semilla).standard_normal(config().embed_dim)
    return vector / np.linalg.norm(vector)


@pytest.fixture(autouse=True)
def embeddings_falsos(monkeypatch):
    """BGE-M3 tarda y pesa: aquí se prueba la lógica. La calidad de la búsqueda la mide la evaluación."""
    monkeypatch.setattr(embeddings, 'vectorizar', lambda textos: [_vector_falso(t) for t in textos])


class Corpus:
    """Copia del corpus real en una carpeta temporal, para modificarla sin tocar el repo."""

    def __init__(self, carpeta: Path):
        self.carpeta = carpeta
        shutil.copytree(CORPUS, carpeta)

    def escribir(self, ruta: str, texto: str, editor: str = 'jrios', fecha: str = '2026-11-30') -> None:
        (self.carpeta / ruta).parent.mkdir(parents=True, exist_ok=True)
        (self.carpeta / ruta).write_text(texto, encoding='utf-8')
        gitlab = yaml.safe_load((self.carpeta / 'gitlab.yaml').read_text(encoding='utf-8'))
        previo = gitlab['historial'].get(ruta, {'autor_original': editor, 'fecha_creacion': fecha})
        gitlab['historial'][ruta] = previo | {'ultimo_editor': editor, 'fecha_modificacion': fecha}
        (self.carpeta / 'gitlab.yaml').write_text(yaml.safe_dump(gitlab, sort_keys=False), encoding='utf-8')

    def borrar(self, ruta: str) -> None:
        (self.carpeta / ruta).unlink()


@pytest.fixture
def corpus(tmp_path) -> Corpus:
    return Corpus(tmp_path / 'corpus')
