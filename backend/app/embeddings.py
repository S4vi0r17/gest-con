"""Embeddings locales con BGE-M3. El modelo se carga una vez, en el primer uso."""

from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from .config import config


@lru_cache
def _modelo() -> SentenceTransformer:
    modelo = SentenceTransformer(config().embed_model, device='cpu')
    dimension = modelo.get_embedding_dimension()
    if dimension != config().embed_dim:
        raise RuntimeError(
            f'{config().embed_model} da vectores de {dimension}; EMBED_DIM dice {config().embed_dim}'
        )
    return modelo


def vectorizar(textos: list[str]) -> list[np.ndarray]:
    """Vectores normalizados: la similitud coseno es el producto punto."""
    return list(_modelo().encode(textos, normalize_embeddings=True, batch_size=16))
