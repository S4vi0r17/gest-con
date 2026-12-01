"""Configuración: variables de entorno (.env y compose.yaml)."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings

RAIZ = Path(__file__).resolve().parents[2]


class Config(BaseSettings):
    db_url: str

    llm_base_url: str = 'https://api.groq.com/openai/v1'
    llm_api_key: str = ''
    llm_model: str = 'qwen/qwen3.8-27b'
    llm_temperature: float = 0.1

    embed_model: str = 'BAAI/bge-m3'
    embed_dim: int = 1024

    top_k_fusion: int = 20
    top_k_llm: int = 6
    umbral_evidencia: float = 0.55
    umbral_aviso_restringido: float = 0.60
    meses_antiguedad: int = 12

    # Firma los tokens del login simulado. En producción, el login es OAuth de GitLab
    sesion_secreto: str = 'solo-para-desarrollo'

    # GitLab simulado: un repositorio por carpeta y gitlab.yaml con proyectos y usuarios
    corpus_dir: Path = RAIZ / 'corpus'


@lru_cache
def config() -> Config:
    return Config()
