"""Detección y enmascarado de secretos. Se usa al indexar y sobre cada respuesta."""

import re
from dataclasses import dataclass

OCULTO = '[SECRETO OCULTO]'

# Se oculta el grupo «valor»: el nombre de la clave queda visible. En orden de prioridad
REGLAS = {
    'clave-privada': re.compile(
        r'(?P<valor>-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----)', re.S
    ),
    'aws-access-key': re.compile(r'(?P<valor>\b(?:AKIA|ASIA)[0-9A-Z]{16}\b)'),
    'gitlab-token': re.compile(r'(?P<valor>\bglpat-[0-9A-Za-z_-]{20,})'),
    'cadena-conexion': re.compile(r'\b[a-z][a-z0-9+.-]*://[^\s:/@]+:(?P<valor>[^\s@/]+)@'),
    'clave-asignada': re.compile(
        r'(?i)\b[\w.-]*(?:password|passwd|pwd|contraseña|secret|token|api[_-]?key)[\w.-]*'
        r'\s*[=:]\s*(?P<valor>[^\s\'"`]{6,})'
    ),
}


@dataclass(frozen=True)
class Hallazgo:
    tipo: str
    linea: int


def enmascarar(texto: str) -> tuple[str, list[Hallazgo]]:
    """Devuelve el texto con cada secreto oculto y los hallazgos, con su línea en el texto original."""
    tramos = []
    for tipo, regla in REGLAS.items():
        for coincidencia in regla.finditer(texto):
            inicio, fin = coincidencia.span('valor')
            if not any(inicio < otro_fin and otro_inicio < fin for otro_inicio, otro_fin, _ in tramos):
                tramos.append((inicio, fin, tipo))

    partes, previo, hallazgos = [], 0, []
    for inicio, fin, tipo in sorted(tramos):
        # Se conservan los saltos de línea: así no se corren las líneas que siguen
        partes += [texto[previo:inicio], OCULTO + '\n' * texto.count('\n', inicio, fin)]
        previo = fin
        hallazgos.append(Hallazgo(tipo, texto.count('\n', 0, inicio) + 1))
    partes.append(texto[previo:])

    return ''.join(partes), hallazgos
