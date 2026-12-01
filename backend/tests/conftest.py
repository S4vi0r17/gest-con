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

from fastapi.testclient import TestClient  # noqa: E402

from app import embeddings, llm  # noqa: E402
from app.config import config  # noqa: E402
from app.db import conexion, inicializar_esquema  # noqa: E402
from app.indexacion import reindexar  # noqa: E402
from app.main import app  # noqa: E402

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
    """Bolsa de palabras: textos que comparten palabras quedan cerca. Predecible para probar la lógica."""
    vector = np.zeros(config().embed_dim)
    for palabra in re.findall(r'\w+', texto.lower()):
        vector[int(hashlib.sha256(palabra.encode()).hexdigest(), 16) % config().embed_dim] += 1
    norma = np.linalg.norm(vector)
    return vector / norma if norma else vector + 1 / np.sqrt(config().embed_dim)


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


class LLMFalso:
    """Devuelve el texto que se le indique y guarda cada prompt para revisar qué recibió."""

    def __init__(self):
        self.respuesta = 'Respuesta de prueba [F1].'
        self.llamadas: list[tuple[str, str]] = []
        self.error: Exception | None = None

    def __call__(self, sistema: str, usuario: str):
        """Entrega la respuesta palabra por palabra, como el streaming real."""
        self.llamadas.append((sistema, usuario))
        if self.error:
            raise self.error
        for palabra in self.respuesta.split(' '):
            yield palabra + ' '
        return llm.Completado(self.respuesta, 100, 20)


@pytest.fixture
def llm_falso(monkeypatch) -> LLMFalso:
    falso = LLMFalso()
    monkeypatch.setattr(llm, 'completar_en_flujo', falso)
    return falso


@pytest.fixture
def indexado(corpus, monkeypatch) -> Corpus:
    """Corpus temporal indexado y usado como GitLab, con umbrales para los vectores falsos."""
    monkeypatch.setattr(config(), 'corpus_dir', corpus.carpeta)
    monkeypatch.setattr(config(), 'umbral_evidencia', 0.05)
    monkeypatch.setattr(config(), 'umbral_aviso_restringido', 0.2)
    reindexar(corpus=corpus.carpeta)
    return corpus


@pytest.fixture
def cliente(indexado, llm_falso) -> TestClient:
    return TestClient(app)


@pytest.fixture
def entrar(cliente):
    """Inicia sesión como un usuario de prueba y devuelve la cabecera con su token."""

    def entrar(usuario: str) -> dict:
        token = cliente.post('/api/auth/login', json={'usuario': usuario}).json()['token']
        return {'authorization': f'Bearer {token}'}

    return entrar


@pytest.fixture
def filas():
    """Corre una consulta SQL en la base de prueba y devuelve sus filas."""

    def filas(sql: str, parametros=None) -> list[dict]:
        with conexion() as con:
            return con.execute(sql, parametros).fetchall()

    return filas
