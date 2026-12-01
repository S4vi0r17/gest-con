"""Indexación: lleva el corpus a la base. Enmascara secretos, corta, detecta idioma y vectoriza."""

import hashlib
import json
import re
import time
from pathlib import Path

import yaml
from langdetect import DetectorFactory, LangDetectException, detect_langs

from . import embeddings, gitlab_simulado
from .config import config
from .db import conexion
from .secretos import OCULTO, enmascarar

DetectorFactory.seed = 0

MAX_CARACTERES = 2000  # ≈ 500 tokens
SOLAPE_PALABRAS = 40  # ≈ 50 tokens
EXCLUIDOS = {'archivado', 'reemplazado'}
IDIOMAS = {'es', 'en'}


def leer_encabezado(texto: str) -> tuple[dict, str, int]:
    """Separa el encabezado YAML. Devuelve encabezado, cuerpo y la línea donde empieza el cuerpo."""
    if texto.startswith('---\n'):
        fin = texto.find('\n---\n', 3)
        if fin != -1:
            encabezado = yaml.safe_load(texto[4:fin]) or {}
            if not isinstance(encabezado, dict):
                raise ValueError('el encabezado YAML no es un diccionario')
            return encabezado, texto[fin + 5 :], texto.count('\n', 0, fin + 5) + 1
    return {}, texto, 1


def cortar(cuerpo: str, linea_inicial: int = 1) -> list[dict]:
    """Un fragmento por sección, con la ruta de títulos. Las secciones largas se dividen con solape."""
    secciones = []
    titulos: list[tuple[int, str]] = []
    actual = {'linea': linea_inicial, 'lineas': [], 'titulos': []}
    en_codigo = False

    for numero, linea in enumerate(cuerpo.split('\n'), start=linea_inicial):
        if linea.lstrip().startswith('```'):
            en_codigo = not en_codigo
        titulo = None if en_codigo else re.match(r'(#{1,6})\s+(.+)', linea)
        if titulo:
            secciones.append(actual)
            nivel = len(titulo[1])
            titulos = [t for t in titulos if t[0] < nivel] + [(nivel, titulo[2].strip())]
            actual = {'linea': numero, 'lineas': [], 'titulos': [t[1] for t in titulos]}
        else:
            actual['lineas'].append(linea)
    secciones.append(actual)

    fragmentos = []
    for seccion in secciones:
        texto = '\n'.join(seccion['lineas']).strip()
        for parte in _dividir(texto) if texto else []:
            fragmentos.append(
                {'seccion': ' > '.join(seccion['titulos']), 'texto': parte, 'linea': seccion['linea']}
            )
    return fragmentos


def _dividir(texto: str) -> list[str]:
    if len(texto) <= MAX_CARACTERES:
        return [texto]

    partes, actual = [], ''
    for bloque in _bloques(texto):
        if actual and len(actual) + len(bloque) > MAX_CARACTERES:
            partes.append(actual)
            actual = ' '.join(actual.split()[-SOLAPE_PALABRAS:]) + '\n\n'
        actual += bloque + '\n\n'
    partes.append(actual)
    return [parte.strip() for parte in partes]


def _bloques(texto: str) -> list[str]:
    """Párrafos, tablas y bloques de código enteros."""
    bloques, actual, en_codigo = [], [], False
    for linea in texto.split('\n'):
        if linea.lstrip().startswith('```'):
            en_codigo = not en_codigo
        if linea.strip() or en_codigo:
            actual.append(linea)
        elif actual:
            bloques.append('\n'.join(actual))
            actual = []
    if actual:
        bloques.append('\n'.join(actual))
    return bloques


def detectar_idioma(texto: str, por_defecto: str) -> str:
    """Español o inglés. El código no cuenta: casi siempre está en inglés."""
    prosa = re.sub(r'```.*?```|`[^`]*`', ' ', texto, flags=re.S)
    if len(prosa.strip()) < 20:
        return por_defecto
    try:
        probables = {idioma.lang: idioma.prob for idioma in detect_langs(prosa)}
    except LangDetectException:
        return por_defecto
    es, en = probables.get('es', 0), probables.get('en', 0)
    if es == en == 0:
        return por_defecto
    return 'es' if es >= en else 'en'


def reindexar(origen: str = 'manual', corpus: Path | None = None) -> dict:
    """Sincroniza la base con el corpus. Solo reprocesa lo que cambió. Se puede correr varias veces."""
    corpus = corpus or config().corpus_dir
    gitlab = gitlab_simulado.leer(corpus)
    inicio = time.monotonic()
    resumen = dict.fromkeys(
        (
            'documentos_leidos',
            'documentos_cambiados',
            'documentos_excluidos',
            'documentos_borrados',
            'fragmentos_creados',
            'hallazgos',
        ),
        0,
    )

    with conexion() as con:
        ejecucion = con.execute(
            'INSERT INTO ejecucion_indexacion (origen) VALUES (%s) RETURNING id', [origen]
        ).fetchone()['id']
        con.commit()
        estado, error = 'error', None
        try:
            with con.transaction():
                vistos, glosarios = set(), []
                for ruta_proyecto, proyecto in gitlab['proyectos'].items():
                    proyecto_id = _guardar_proyecto(con, ruta_proyecto, proyecto)
                    carpeta = corpus / ruta_proyecto
                    for archivo in sorted(carpeta.rglob('*.md')):
                        ruta = archivo.relative_to(carpeta).as_posix()
                        vistos.add((proyecto_id, ruta))
                        resumen['documentos_leidos'] += 1
                        texto = archivo.read_text(encoding='utf-8')
                        historial = gitlab['historial'].get(f'{ruta_proyecto}/{ruta}')
                        if historial is None:
                            raise ValueError(f'{ruta_proyecto}/{ruta} no tiene historial en gitlab.yaml')
                        _indexar_documento(con, proyecto_id, proyecto, ruta, texto, historial, resumen)
                        if leer_encabezado(texto)[0].get('tipo') == 'glosario':
                            glosarios.append(texto)
                resumen['documentos_borrados'] = _borrar_ausentes(con, vistos)
                _cargar_glosario(con, glosarios)
            estado = 'ok'
        except Exception as excepcion:
            error = str(excepcion)
            raise
        finally:
            con.execute(
                """UPDATE ejecucion_indexacion SET fin = now(), estado = %(estado)s, error = %(error)s,
                   duracion_ms = %(duracion_ms)s, documentos_leidos = %(documentos_leidos)s,
                   documentos_cambiados = %(documentos_cambiados)s,
                   documentos_excluidos = %(documentos_excluidos)s,
                   documentos_borrados = %(documentos_borrados)s,
                   fragmentos_creados = %(fragmentos_creados)s,
                   hallazgos = %(hallazgos)s
                   WHERE id = %(id)s""",
                resumen
                | {
                    'id': ejecucion,
                    'estado': estado,
                    'error': error,
                    'duracion_ms': round((time.monotonic() - inicio) * 1000),
                },
            )
            con.commit()

    return resumen


def _guardar_proyecto(con, ruta: str, proyecto: dict) -> int:
    return con.execute(
        """INSERT INTO proyecto (gitlab_id, ruta, nombre, lider) VALUES (%s, %s, %s, %s)
           ON CONFLICT (ruta) DO UPDATE SET gitlab_id = EXCLUDED.gitlab_id, nombre = EXCLUDED.nombre,
           lider = EXCLUDED.lider
           RETURNING id""",
        [proyecto['id'], ruta, proyecto['nombre'], proyecto['lider']],
    ).fetchone()['id']


def _indexar_documento(con, proyecto_id, proyecto, ruta, texto, historial, resumen) -> None:
    # El historial entra al hash: cambiar el último editor también reindexa
    huella = hashlib.sha256((texto + json.dumps(historial, sort_keys=True, default=str)).encode()).hexdigest()
    existente = con.execute(
        'SELECT hash_contenido FROM documento WHERE proyecto_id = %s AND ruta = %s', [proyecto_id, ruta]
    ).fetchone()
    if existente and existente['hash_contenido'] == huella:
        return
    resumen['documentos_cambiados'] += 1

    enmascarado, hallazgos = enmascarar(texto)
    encabezado, cuerpo, linea_cuerpo = leer_encabezado(enmascarado)
    estado = encabezado.get('estado') or 'vigente'
    excluido = estado in EXCLUIDOS
    fragmentos = [] if excluido else cortar(cuerpo, linea_cuerpo)

    idioma_encabezado = encabezado.get('idioma')
    idioma_cuerpo = detectar_idioma(cuerpo, idioma_encabezado if idioma_encabezado in IDIOMAS else 'es')
    for fragmento in fragmentos:
        fragmento['idioma'] = detectar_idioma(fragmento['texto'], idioma_cuerpo)
    titulo = re.search(r'^#\s+(.+)$', cuerpo, re.M)

    documento_id = con.execute(
        """INSERT INTO documento (proyecto_id, ruta, titulo, tipo, tema, idioma, fecha_creacion,
               fecha_modificacion, autor_original, ultimo_editor, responsable, estado, reemplazado_por,
               proxima_revision, tiene_encabezado, hash_contenido)
           VALUES (%(proyecto_id)s, %(ruta)s, %(titulo)s, %(tipo)s, %(tema)s, %(idioma)s, %(fecha_creacion)s,
               %(fecha_modificacion)s, %(autor_original)s, %(ultimo_editor)s, %(responsable)s, %(estado)s,
               %(reemplazado_por)s, %(proxima_revision)s, %(tiene_encabezado)s, %(hash_contenido)s)
           ON CONFLICT (proyecto_id, ruta) DO UPDATE SET titulo = EXCLUDED.titulo, tipo = EXCLUDED.tipo,
               tema = EXCLUDED.tema, idioma = EXCLUDED.idioma, fecha_creacion = EXCLUDED.fecha_creacion,
               fecha_modificacion = EXCLUDED.fecha_modificacion, autor_original = EXCLUDED.autor_original,
               ultimo_editor = EXCLUDED.ultimo_editor, responsable = EXCLUDED.responsable,
               estado = EXCLUDED.estado, reemplazado_por = EXCLUDED.reemplazado_por,
               proxima_revision = EXCLUDED.proxima_revision, tiene_encabezado = EXCLUDED.tiene_encabezado,
               hash_contenido = EXCLUDED.hash_contenido, indexado_en = now()
           RETURNING id""",
        {
            'proyecto_id': proyecto_id,
            'ruta': ruta,
            'titulo': titulo[1].strip() if titulo else Path(ruta).stem,
            'tipo': encabezado.get('tipo'),
            'tema': encabezado.get('tema'),
            'idioma': idioma_encabezado or _idioma_documento([f['idioma'] for f in fragmentos]),
            'fecha_creacion': historial['fecha_creacion'],
            'fecha_modificacion': historial['fecha_modificacion'],
            'autor_original': historial['autor_original'],
            'ultimo_editor': historial['ultimo_editor'],
            'responsable': encabezado.get('responsable'),
            'estado': estado,
            'reemplazado_por': encabezado.get('reemplazado_por') or None,
            'proxima_revision': encabezado.get('proxima_revision') or None,
            'tiene_encabezado': bool(encabezado),
            'hash_contenido': huella,
        },
    ).fetchone()['id']
    con.execute('DELETE FROM fragmento WHERE documento_id = %s', [documento_id])
    con.execute('DELETE FROM hallazgo_secreto WHERE documento_id = %s', [documento_id])

    if excluido:
        resumen['documentos_excluidos'] += 1
    vectores = embeddings.vectorizar(
        [f'{proyecto["nombre"]} / {ruta}\n{f["seccion"]}\n\n{f["texto"]}' for f in fragmentos]
    )
    for orden, (fragmento, vector) in enumerate(zip(fragmentos, vectores, strict=True), start=1):
        fragmento['id'] = con.execute(
            """INSERT INTO fragmento (documento_id, proyecto_id, orden, seccion, texto, idioma,
                   hash_contenido, estado_secreto, embedding)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
            [
                documento_id,
                proyecto_id,
                orden,
                fragmento['seccion'],
                fragmento['texto'],
                fragmento['idioma'],
                hashlib.sha256(fragmento['texto'].encode()).hexdigest(),
                'enmascarado' if OCULTO in fragmento['texto'] else 'limpio',
                vector,
            ],
        ).fetchone()['id']
    resumen['fragmentos_creados'] += len(fragmentos)

    for hallazgo in hallazgos:
        contenedor = [f for f in fragmentos if f['linea'] <= hallazgo.linea]
        con.execute(
            """INSERT INTO hallazgo_secreto (documento_id, fragmento_id, tipo, linea, notificado_a)
               VALUES (%s, %s, %s, %s, %s)""",
            [
                documento_id,
                contenedor[-1]['id'] if contenedor else None,
                hallazgo.tipo,
                hallazgo.linea,
                proyecto['lider'],
            ],
        )
    resumen['hallazgos'] += len(hallazgos)


def _idioma_documento(idiomas: list[str]) -> str | None:
    if not idiomas:
        return None
    espanol = idiomas.count('es') / len(idiomas)
    if 0.2 <= espanol <= 0.8:
        return 'mixto'
    return 'es' if espanol > 0.5 else 'en'


def _borrar_ausentes(con, vistos: set[tuple[int, str]]) -> int:
    """Un archivo que ya no está en el corpus sale de la base con sus fragmentos."""
    borrados = 0
    for documento in con.execute('SELECT id, proyecto_id, ruta FROM documento').fetchall():
        if (documento['proyecto_id'], documento['ruta']) not in vistos:
            con.execute('DELETE FROM documento WHERE id = %s', [documento['id']])
            borrados += 1
    return borrados


def _cargar_glosario(con, glosarios: list[str]) -> None:
    """Recarga los términos desde las tablas de los documentos de tipo glosario vigentes."""
    con.execute('DELETE FROM termino_glosario')
    for texto in glosarios:
        encabezado, cuerpo, _ = leer_encabezado(texto)
        if encabezado.get('estado', 'vigente') in EXCLUIDOS:
            continue
        for termino_es, termino_en, definicion in _filas_de_tabla(cuerpo):
            con.execute(
                """INSERT INTO termino_glosario (termino_es, termino_en, definicion) VALUES (%s, %s, %s)
                   ON CONFLICT DO NOTHING""",
                [termino_es, termino_en, definicion],
            )


def _filas_de_tabla(cuerpo: str) -> list[tuple[str, str, str]]:
    """Filas de tres columnas que van después de la línea separadora de una tabla markdown."""
    filas, en_tabla = [], False
    for linea in cuerpo.splitlines():
        if not linea.startswith('|'):
            en_tabla = False
            continue
        celdas = [celda.strip() for celda in linea.strip().strip('|').split('|')]
        if all(set(celda) <= set('-: ') for celda in celdas):
            en_tabla = True
        elif en_tabla and len(celdas) == 3:
            filas.append(tuple(celdas))
    return filas
