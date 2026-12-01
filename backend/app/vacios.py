"""Ciclo SECI: vacíos de conocimiento, borrador asistido por IA y publicación en el corpus."""

import re
import unicodedata

import yaml
from fastapi import HTTPException

from . import auditoria, corpus, generacion, gitlab_simulado
from .db import conexion
from .indexacion import leer_encabezado
from .permisos import SinPermiso, proveedor, registrar_usuario

ADVERTENCIA = (
    'La IA no dejó marcadores [COMPLETAR: …]: revisa que no haya inventado datos técnicos antes de publicar.'
)


def normalizar(pregunta: str) -> str:
    """Minúsculas, sin tildes, signos ni espacios de más: agrupa la misma pregunta escrita distinto."""
    sin_tildes = unicodedata.normalize('NFKD', pregunta).encode('ascii', 'ignore').decode()
    return ' '.join(re.findall(r'[a-z0-9]+', sin_tildes.lower()))


def listar(con) -> list[dict]:
    """Preguntas sin evidencia agrupadas por texto, con su borrador y su documento si ya se resolvieron."""
    consultas = con.execute(
        """SELECT c.id, c.texto, c.idioma, c.creado_en FROM consulta c
           JOIN respuesta r ON r.consulta_id = c.id
           WHERE NOT r.con_evidencia AND c.modo = 'normal' ORDER BY c.id DESC"""
    ).fetchall()
    grupos: dict[str, dict] = {}
    for consulta in consultas:
        clave = normalizar(consulta['texto'])
        if clave in grupos:
            grupos[clave]['veces'] += 1
            continue
        # La consulta más reciente identifica al vacío y da el texto que se muestra
        grupos[clave] = {
            'id': consulta['id'],
            'pregunta': consulta['texto'],
            'idioma': consulta['idioma'],
            'veces': 1,
            'ultima': consulta['creado_en'],
            'borrador': None,
            'documento': None,
        }

    borradores = con.execute(
        """SELECT DISTINCT ON (b.pregunta_normalizada) b.id, b.pregunta_normalizada, b.estado,
               p.ruta AS proyecto, d.ruta AS documento
           FROM borrador b JOIN proyecto p ON p.id = b.proyecto_id
           LEFT JOIN documento d ON d.id = b.documento_id AND d.estado = 'vigente'
           WHERE b.pregunta_normalizada = ANY(%s) ORDER BY b.pregunta_normalizada, b.id DESC""",
        [list(grupos)],
    ).fetchall()
    for borrador in borradores:
        if borrador['estado'] == 'publicado' and not borrador['documento']:
            continue  # su documento se borró o se archivó: el vacío vuelve a quedar abierto
        vacio = grupos[borrador['pregunta_normalizada']]
        vacio['borrador'] = {'id': borrador['id'], 'estado': borrador['estado']}
        if borrador['documento']:
            vacio['documento'] = {
                'proyecto': borrador['proyecto'],
                'ruta': borrador['documento'],
                'enlace': gitlab_simulado.enlace(borrador['proyecto'], borrador['documento']),
            }

    # Primero lo pendiente y lo más preguntado
    return sorted(grupos.values(), key=lambda v: (v['documento'] is not None, -v['veces'], -v['id']))


def redactar(consulta_id: int, proyecto: str, usuario: str) -> tuple[dict, bool]:
    """Genera el borrador de un vacío. Si ya hay uno pendiente, lo devuelve. Indica si es nuevo."""
    if proyecto not in proveedor.proyectos_autorizados(usuario):
        raise SinPermiso(proyecto)
    with conexion() as con:
        consulta = con.execute(
            """SELECT c.texto, c.idioma FROM consulta c JOIN respuesta r ON r.consulta_id = c.id
               WHERE c.id = %s AND NOT r.con_evidencia AND c.modo = 'normal'""",
            [consulta_id],
        ).fetchone()
        if not consulta:
            raise HTTPException(404, 'No se encontró ese vacío de conocimiento.')
        clave = normalizar(consulta['texto'])
        previo = con.execute(
            """SELECT b.id, b.estado, d.id AS vigente FROM borrador b
               LEFT JOIN documento d ON d.id = b.documento_id AND d.estado = 'vigente'
               WHERE b.pregunta_normalizada = %s ORDER BY b.id DESC LIMIT 1""",
            [clave],
        ).fetchone()
        if previo and previo['estado'] == 'publicado' and previo['vigente']:
            raise HTTPException(409, 'Ese vacío ya se resolvió con un documento publicado.')
        if previo and previo['estado'] == 'borrador':
            return _detalle(con, previo['id']), False

    # Fuera de la conexión: no se retiene la base mientras el LLM escribe
    idioma = consulta['idioma'] or 'es'
    cuerpo = _limpiar(generacion.borrador(consulta['texto'], idioma), consulta['texto'])
    encabezado = {'estado': 'borrador', 'tipo': 'guia', 'tema': '[COMPLETAR: tema]', 'idioma': idioma}
    contenido = _con_encabezado(encabezado, cuerpo)

    with conexion() as con:
        usuario_id = registrar_usuario(con, usuario)
        borrador_id = con.execute(
            """INSERT INTO borrador (pregunta, pregunta_normalizada, proyecto_id, idioma, contenido,
                   usuario_id)
               SELECT %s, %s, id, %s, %s, %s FROM proyecto WHERE ruta = %s RETURNING id""",
            [consulta['texto'], clave, idioma, contenido, usuario_id, proyecto],
        ).fetchone()['id']
        auditoria.registrar(
            con,
            'borrador-generado',
            usuario_id,
            consulta_id,
            {'borrador_id': borrador_id, 'proyecto': proyecto},
        )
        borrador = _detalle(con, borrador_id)
    # Regla crítica: sin marcadores, la IA pudo haber inventado lo que no sabe
    if generacion.MARCADOR not in cuerpo:
        borrador['advertencia'] = ADVERTENCIA
    return borrador, True


def obtener(borrador_id: int) -> dict:
    with conexion() as con:
        return _detalle(con, borrador_id)


def guardar(borrador_id: int, contenido: str, usuario: str) -> dict:
    """Guarda la edición del ingeniero. El encabezado YAML tiene que seguir siendo válido."""
    _validar(contenido)
    with conexion() as con:
        _pendiente(con, borrador_id)
        con.execute('UPDATE borrador SET contenido = %s WHERE id = %s', [contenido, borrador_id])
        auditoria.registrar(
            con, 'borrador-editado', registrar_usuario(con, usuario), detalle={'borrador_id': borrador_id}
        )
        return _detalle(con, borrador_id)


def publicar(borrador_id: int, usuario: str) -> dict:
    """Pasa el borrador a vigente, lo guarda en el proyecto y lo indexa. Así el vacío queda resuelto."""
    with conexion() as con:
        borrador = _pendiente(con, borrador_id)
    marcadores = borrador['contenido'].count(generacion.MARCADOR)
    if marcadores:
        raise HTTPException(
            422, f'Quedan {marcadores} marcadores [COMPLETAR: …] por llenar antes de publicar.'
        )
    encabezado, cuerpo = _validar(borrador['contenido'])
    if borrador['proyecto'] not in proveedor.proyectos_autorizados(usuario):
        raise SinPermiso(borrador['proyecto'])

    titulo = re.search(r'^#\s+(.+)$', cuerpo, re.M)
    nombre = corpus.nombre_de_archivo(titulo[1] if titulo else borrador['pregunta'])
    texto = _con_encabezado(encabezado | {'estado': 'vigente'}, cuerpo)
    try:
        corpus.guardar(borrador['proyecto'], nombre, texto, usuario, origen='publicacion', reemplazar=False)
    except corpus.YaExiste as error:
        raise HTTPException(409, f'Ya existe {error}. Cambia el título del borrador.') from error

    with conexion() as con:
        documento_id = con.execute(
            """SELECT d.id FROM documento d JOIN proyecto p ON p.id = d.proyecto_id
               WHERE p.ruta = %s AND d.ruta = %s""",
            [borrador['proyecto'], nombre],
        ).fetchone()['id']
        con.execute(
            """UPDATE borrador SET estado = 'publicado', contenido = %s, documento_id = %s,
                   publicado_en = now()
               WHERE id = %s""",
            [texto, documento_id, borrador_id],
        )
        auditoria.registrar(
            con,
            'borrador-publicado',
            registrar_usuario(con, usuario),
            detalle={'borrador_id': borrador_id, 'documento': f'{borrador["proyecto"]}/{nombre}'},
        )
    return {
        'documento_id': documento_id,
        'proyecto': borrador['proyecto'],
        'ruta': nombre,
        'enlace': gitlab_simulado.enlace(borrador['proyecto'], nombre),
        'pregunta': borrador['pregunta'],
    }


def _detalle(con, borrador_id: int) -> dict:
    borrador = con.execute(
        """SELECT b.id, b.pregunta, b.idioma, b.contenido, b.estado, b.creado_en, b.publicado_en,
               p.ruta AS proyecto, p.nombre AS proyecto_nombre, d.ruta AS documento
           FROM borrador b JOIN proyecto p ON p.id = b.proyecto_id
           LEFT JOIN documento d ON d.id = b.documento_id
           WHERE b.id = %s""",
        [borrador_id],
    ).fetchone()
    if not borrador:
        raise HTTPException(404, 'No se encontró ese borrador.')
    enlace = (
        gitlab_simulado.enlace(borrador['proyecto'], borrador['documento']) if borrador['documento'] else None
    )
    return borrador | {
        'advertencia': None,
        'marcadores': borrador['contenido'].count(generacion.MARCADOR),
        'enlace': enlace,
    }


def _pendiente(con, borrador_id: int) -> dict:
    borrador = _detalle(con, borrador_id)
    if borrador['estado'] != 'borrador':
        raise HTTPException(409, 'Ese borrador ya se publicó.')
    return borrador


def _validar(contenido: str) -> tuple[dict, str]:
    if len(contenido.encode()) > corpus.TAMANO_MAXIMO:
        raise HTTPException(413, 'El borrador pasa de 512 KB.')
    try:
        encabezado, cuerpo, _ = leer_encabezado(contenido)
    except (ValueError, yaml.YAMLError) as error:
        raise HTTPException(400, 'El encabezado YAML del borrador tiene errores.') from error
    return encabezado, cuerpo


def _limpiar(texto: str, pregunta: str) -> str:
    """Quita lo que el modelo agrega por su cuenta: un bloque ``` que envuelve todo o un encabezado YAML."""
    texto = re.sub(r'^```(?:markdown|md)?\n(.*)\n```$', r'\1', texto.strip(), flags=re.S)
    try:
        cuerpo = leer_encabezado(texto)[1].strip()
    except ValueError, yaml.YAMLError:
        cuerpo = texto
    return cuerpo if cuerpo.startswith('# ') else f'# {pregunta}\n\n{cuerpo}'


def _con_encabezado(encabezado: dict, cuerpo: str) -> str:
    yaml_texto = yaml.safe_dump(encabezado, sort_keys=False, allow_unicode=True)
    return f'---\n{yaml_texto}---\n\n{cuerpo.strip()}\n'
