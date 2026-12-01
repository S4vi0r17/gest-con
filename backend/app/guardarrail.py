"""Guardarraíl de salida: citas válidas, secretos ocultos y etiqueta de IA."""

import re

from .secretos import enmascarar

ETIQUETA = {
    'es': 'Respuesta generada por IA; verifique la fuente.',
    'en': 'AI-generated answer; verify the source.',
}
ABSTENCION = {
    'es': 'No encontré información en la documentación a la que tienes acceso para responder esta pregunta.',
    'en': 'I could not find information in the documentation you can access to answer this question.',
}
AVISO_RESTRINGIDO = {
    'es': 'Puede haber información relevante en proyectos a los que no tienes acceso: {proyectos}. '
    'Solicita acceso a su responsable.',
    'en': 'There may be relevant information in projects you cannot access: {proyectos}. '
    'Ask their owner for access.',
}


def validar_citas(texto: str, enviados: int) -> tuple[str, list[int], int]:
    """Quita las citas a fragmentos no enviados. Devuelve el texto, las citas válidas y cuántas quitó."""
    # El modelo a veces agrupa: [F1, F3] pasa a [F1] [F3]
    texto = re.sub(
        r'\[(F\d+(?:\s*,\s*F\d+)+)\]', lambda m: ' '.join(f'[{c.strip()}]' for c in m[1].split(',')), texto
    )
    validas, invalidas = [], 0

    def revisar(cita: re.Match) -> str:
        nonlocal invalidas
        numero = int(cita[1])
        if 1 <= numero <= enviados:
            if numero not in validas:
                validas.append(numero)
            return cita[0]
        invalidas += 1
        return ''

    texto = re.sub(r'\[F(\d+)\]', revisar, texto)
    return re.sub(r'[ \t]{2,}', ' ', texto).strip(), validas, invalidas


def ocultar_secretos(texto: str) -> tuple[str, int]:
    """Filtro de salida: un secreto nunca se muestra, aunque el LLM lo escriba (RNF3)."""
    enmascarado, hallazgos = enmascarar(texto)
    return enmascarado, len(hallazgos)
