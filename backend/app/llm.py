"""Cliente del LLM compatible con OpenAI: Groq en el piloto; ModelArts u Ollama cambiando el .env (R5)."""

import re
from dataclasses import dataclass
from functools import lru_cache

import openai

from .config import config


class ErrorLLM(Exception):
    """El LLM no respondió. El mensaje se muestra al usuario."""


@dataclass
class Completado:
    texto: str
    tokens_entrada: int
    tokens_salida: int


@lru_cache
def _cliente() -> openai.OpenAI:
    # El SDK reintenta con espera exponencial ante 429 y errores 5xx, y respeta el Retry-After
    return openai.OpenAI(
        base_url=config().llm_base_url, api_key=config().llm_api_key, max_retries=4, timeout=60
    )


def completar(sistema: str, usuario: str) -> Completado:
    if not config().llm_api_key:
        raise ErrorLLM('Falta configurar la clave del servicio de IA (LLM_API_KEY).')
    try:
        respuesta = _cliente().chat.completions.create(
            model=config().llm_model,
            temperature=config().llm_temperature,
            max_tokens=800,
            messages=[{'role': 'system', 'content': sistema}, {'role': 'user', 'content': usuario}],
        )
    except openai.RateLimitError as error:
        raise ErrorLLM(
            'Se alcanzó el límite de uso del servicio de IA. Intenta de nuevo en un minuto.'
        ) from error
    except openai.APIError as error:
        raise ErrorLLM('El servicio de IA no responde. Intenta de nuevo en unos segundos.') from error

    # Respaldo: si el modelo razona en voz alta, eso no es parte de la respuesta
    texto = re.sub(r'<think>.*?</think>', '', respuesta.choices[0].message.content or '', flags=re.S)
    return Completado(texto.strip(), respuesta.usage.prompt_tokens, respuesta.usage.completion_tokens)
