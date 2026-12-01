"""Recuperación híbrida: densa (BGE-M3) + léxica (tsvector), fusionadas con RRF (D9).

El filtro de permisos y de estado va dentro de cada búsqueda, antes de la similitud.
"""

import re
from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from . import embeddings
from .config import config

RRF_K = 60
PALABRAS_VACIAS = {
    'como', 'cómo', 'cual', 'cuál', 'cuales', 'cuáles', 'donde', 'dónde', 'para', 'por', 'que', 'qué', 'con',
    'los', 'las', 'del', 'una', 'uno', 'unos', 'unas', 'este', 'esta', 'esto', 'hay', 'son', 'está', 'debo',
    'the', 'and', 'for', 'with', 'what', 'which', 'how', 'does', 'that', 'this', 'from', 'are', 'can',
}  # fmt: skip

# El índice HNSW filtra después de buscar: el barrido iterativo garantiza llegar a k resultados permitidos
BARRIDO_ITERATIVO = "SET hnsw.iterative_scan = 'relaxed_order'"


@dataclass
class Resultado:
    fragmentos: list[dict]
    mejor_similitud: float
    vector: np.ndarray
    glosario: list[tuple[str, str]]


def fusionar(listas: list[list[int]], k: int = RRF_K) -> list[int]:
    """Reciprocal Rank Fusion (Cormack et al., 2009): suma 1 / (k + posición) en cada lista."""
    puntajes: dict[int, float] = defaultdict(float)
    for lista in listas:
        for posicion, identificador in enumerate(lista, start=1):
            puntajes[identificador] += 1 / (k + posicion)
    return sorted(puntajes, key=puntajes.get, reverse=True)


def terminos_del_glosario(con, pregunta: str) -> list[tuple[str, str]]:
    """Pares español-inglés del glosario que aparecen en la pregunta, en cualquiera de los dos idiomas."""
    encontrados = []
    for termino in con.execute('SELECT termino_es, termino_en FROM termino_glosario').fetchall():
        es, en = termino['termino_es'], termino['termino_en']
        if any(re.search(rf'\b{re.escape(t)}\b', pregunta, re.I) for t in (es, en)):
            encontrados.append((es, en))
    return encontrados


def buscar(
    con, pregunta: str, proyectos: list[int], tipos: list[str] | None = None, idiomas: list[str] | None = None
) -> Resultado:
    """Los mejores fragmentos vigentes de los proyectos dados, con filtros opcionales de tipo e idioma."""
    vector = embeddings.vectorizar([pregunta])[0]
    glosario = terminos_del_glosario(con, pregunta)
    k = config().top_k_fusion
    filtro = 'f.proyecto_id = ANY(%(proyectos)s) AND d.estado = %(vigente)s'
    filtro += ' AND d.tipo = ANY(%(tipos)s)' if tipos else ''
    filtro += ' AND f.idioma = ANY(%(idiomas)s)' if idiomas else ''
    parametros = {
        'proyectos': proyectos,
        'vigente': 'vigente',
        'tipos': tipos,
        'idiomas': idiomas,
        'vector': vector,
        'k': k,
    }

    con.execute(BARRIDO_ITERATIVO)
    densos = con.execute(
        f"""SELECT f.id, 1 - (f.embedding <=> %(vector)s) AS similitud
            FROM fragmento f JOIN documento d ON d.id = f.documento_id
            WHERE {filtro} ORDER BY f.embedding <=> %(vector)s LIMIT %(k)s""",
        parametros,
    ).fetchall()

    palabras = _palabras_clave(pregunta + ' ' + ' '.join(es + ' ' + en for es, en in glosario))
    lexicos = []
    if palabras:
        lexicos = con.execute(
            f"""SELECT f.id FROM fragmento f JOIN documento d ON d.id = f.documento_id,
                    websearch_to_tsquery('simple', %(consulta)s) AS consulta
                WHERE {filtro} AND f.tsv @@ consulta
                ORDER BY ts_rank(f.tsv, consulta) DESC LIMIT %(k)s""",
            parametros | {'consulta': ' OR '.join(palabras)},
        ).fetchall()

    similitudes = {fila['id']: float(fila['similitud']) for fila in densos}
    orden = fusionar([[f['id'] for f in densos], [f['id'] for f in lexicos]])[:k]
    return Resultado(
        fragmentos=_detalles(con, orden, similitudes),
        mejor_similitud=max(similitudes.values(), default=0.0),
        vector=vector,
        glosario=glosario,
    )


def estados(con, proyectos: list[int]) -> list[dict]:
    """CU3: fragmentos de los informes de estado vigentes, del más reciente al más antiguo."""
    filas = con.execute(
        """SELECT f.id FROM fragmento f JOIN documento d ON d.id = f.documento_id
           WHERE f.proyecto_id = ANY(%s) AND d.estado = 'vigente' AND d.tipo = 'estado-proyecto'
           ORDER BY d.fecha_modificacion DESC, d.id, f.orden LIMIT %s""",
        [proyectos, config().top_k_llm],
    ).fetchall()
    return _detalles(con, [fila['id'] for fila in filas], {})


def proyectos_restringidos(con, vector: np.ndarray, autorizados: list[int]) -> list[str]:
    """Nombres de proyectos sin permiso con algo parecido a la pregunta. Nunca devuelve contenido (RF6)."""
    filas = con.execute(
        """SELECT p.nombre FROM fragmento f
           JOIN documento d ON d.id = f.documento_id JOIN proyecto p ON p.id = f.proyecto_id
           WHERE NOT (f.proyecto_id = ANY(%(autorizados)s)) AND d.estado = 'vigente'
           GROUP BY p.nombre HAVING max(1 - (f.embedding <=> %(vector)s)) >= %(umbral)s
           ORDER BY p.nombre""",
        {'autorizados': autorizados, 'vector': vector, 'umbral': config().umbral_aviso_restringido},
    ).fetchall()
    return [fila['nombre'] for fila in filas]


def _palabras_clave(texto: str) -> list[str]:
    palabras = re.findall(r'\w+', texto.lower())
    return list(dict.fromkeys(p for p in palabras if len(p) >= 3 and p not in PALABRAS_VACIAS))


def _detalles(con, orden: list[int], similitudes: dict[int, float]) -> list[dict]:
    if not orden:
        return []
    filas = con.execute(
        """SELECT f.id, f.documento_id, f.seccion, f.texto, f.idioma, d.ruta, d.titulo, d.fecha_modificacion,
               d.autor_original, d.ultimo_editor, p.ruta AS proyecto_ruta, p.nombre AS proyecto
           FROM fragmento f JOIN documento d ON d.id = f.documento_id JOIN proyecto p ON p.id = f.proyecto_id
           WHERE f.id = ANY(%s)""",
        [orden],
    ).fetchall()
    por_id = {fila['id']: fila | {'similitud': similitudes.get(fila['id'])} for fila in filas}
    return [por_id[identificador] for identificador in orden]
