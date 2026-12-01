"""Cliente del LLM compatible con OpenAI: Groq en el piloto; ModelArts u Ollama cambiando el .env (R5)."""

import re
from collections.abc import Generator
from dataclasses import dataclass
from functools import lru_cache

import openai

from .config import config

# Tope de la respuesta: alcanza para unas frases con citas y cuida el límite por minuto de Groq
MAX_TOKENS_RESPUESTA = 800


class ErrorLLM(Exception):
    """El LLM no respondió. El mensaje se muestra al usuario."""


@dataclass
class Completado:
    texto: str
    tokens_entrada: int | None
    tokens_salida: int | None


@lru_cache
def _cliente() -> openai.OpenAI:
    # El SDK reintenta con espera exponencial ante 429 y errores 5xx, y respeta el Retry-After
    return openai.OpenAI(
        base_url=config().llm_base_url, api_key=config().llm_api_key, max_retries=4, timeout=60
    )


def completar_en_flujo(sistema: str, usuario: str) -> Generator[str, None, Completado]:
    """Entrega el texto a medida que llega. Al terminar, devuelve el texto completo y los tokens."""
    if not config().llm_api_key:
        raise ErrorLLM('Falta configurar la clave del servicio de IA (LLM_API_KEY).')
    acumulado, emitido, uso = '', 0, None
    try:
        flujo = _cliente().chat.completions.create(
            model=config().llm_model,
            temperature=config().llm_temperature,
            max_tokens=MAX_TOKENS_RESPUESTA,
            stream=True,
            stream_options={'include_usage': True},
            messages=[{'role': 'system', 'content': sistema}, {'role': 'user', 'content': usuario}],
        )
        for evento in flujo:
            uso = evento.usage or uso
            if evento.choices and evento.choices[0].delta.content:
                acumulado += evento.choices[0].delta.content
                visible = _sin_razonamiento(acumulado)
                if len(visible) > emitido:
                    yield visible[emitido:]
                    emitido = len(visible)
    except openai.RateLimitError as error:
        raise ErrorLLM(
            'Se alcanzó el límite de uso del servicio de IA. Intenta de nuevo en un minuto.'
        ) from error
    except openai.APIError as error:
        raise ErrorLLM('El servicio de IA no responde. Intenta de nuevo en unos segundos.') from error

    return Completado(
        _sin_razonamiento(acumulado).strip(),
        uso.prompt_tokens if uso else None,
        uso.completion_tokens if uso else None,
    )


def completar(sistema: str, usuario: str) -> Completado:
    """La respuesta entera, sin streaming: para el borrador y la ruta de lectura."""
    generador = completar_en_flujo(sistema, usuario)
    while True:
        try:
            next(generador)
        except StopIteration as fin:
            return fin.value


def _sin_razonamiento(texto: str) -> str:
    """Respaldo: si el modelo razona en voz alta, eso no es parte de la respuesta."""
    return re.sub(r'<think>.*?(</think>|$)', '', texto, flags=re.S)
