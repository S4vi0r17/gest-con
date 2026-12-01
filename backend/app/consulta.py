"""Flujo de consulta del diseño, en su orden: permisos, recuperación, detección restringida, LLM,
guardarraíl y registro. El contenido no autorizado nunca llega al LLM ni al cliente."""

import time
from collections.abc import Iterator
from datetime import date

from psycopg.types.json import Jsonb

from . import auditoria, generacion, gitlab_simulado, guardarrail, permisos, recuperacion
from .config import config
from .db import conexion
from .indexacion import detectar_idioma
from .llm import ErrorLLM

# Lo último del flujo se retiene: un secreto a medio escribir no se emite antes de reconocerlo.
# Una clave privada es más larga que la cola: desde un BEGIN sin cerrar se retiene todo
COLA_RETENIDA = 80
INICIO_CLAVE = '-----BEGIN'

# Promedio del calendario gregoriano: 365,25 / 12
DIAS_POR_MES = 30.44


def validar_filtros(usuario: str, proyectos: list[str] | None) -> None:
    autorizados = permisos.proveedor.proyectos_autorizados(usuario)
    for proyecto in proyectos or []:
        if proyecto not in autorizados:
            raise permisos.SinPermiso(proyecto)


def consultar(usuario: str, pregunta: str, **filtros) -> dict:
    """La consulta completa, sin streaming: para los tests y la evaluación."""
    for evento, datos in flujo(usuario, pregunta, **filtros):
        if evento == 'final':
            return datos
    raise RuntimeError('el flujo de consulta terminó sin evento final')


def flujo(
    usuario: str,
    pregunta: str,
    proyectos: list[str] | None = None,
    tipos: list[str] | None = None,
    idiomas: list[str] | None = None,
    modo: str = 'normal',
) -> Iterator[tuple[str, dict]]:
    """Eventos de la consulta: meta, aviso (si hay), token (texto parcial) y final (respuesta validada).

    En modo `estado-proyecto` (CU3) se usan los informes de estado por fecha, sin búsqueda ni umbral."""
    inicio = time.monotonic()
    validar_filtros(usuario, proyectos)
    perfil = permisos.proveedor.usuario(usuario) or {}
    autorizados = permisos.proveedor.proyectos_autorizados(usuario)
    latencias = {'permisos_ms': _ms(inicio)}
    idioma = detectar_idioma(pregunta, perfil.get('idioma', 'es'))
    yield 'meta', {'idioma': idioma}

    inicio_recuperacion = time.monotonic()
    with conexion() as con:
        ids = _ids_de_proyectos(con, autorizados)
        # Un proyecto autorizado puede no estar indexado todavía: se omite
        busqueda = [ids[p] for p in proyectos if p in ids] if proyectos else list(ids.values())
        if modo == 'estado-proyecto':
            enviados, glosario, restringidos = recuperacion.estados(con, busqueda), [], []
            con_evidencia = bool(enviados)
        else:
            resultado = recuperacion.buscar(con, pregunta, busqueda, tipos, idiomas)
            restringidos = recuperacion.proyectos_restringidos(con, resultado.vector, list(ids.values()))
            enviados, glosario = resultado.fragmentos[: config().top_k_llm], resultado.glosario
            con_evidencia = bool(enviados) and resultado.mejor_similitud >= config().umbral_evidencia
    latencias['recuperacion_ms'] = _ms(inicio_recuperacion)

    aviso = None
    if restringidos:
        mensaje = guardarrail.AVISO_RESTRINGIDO[idioma].format(proyectos=', '.join(restringidos))
        aviso = {'proyectos': restringidos, 'mensaje': mensaje}
        yield 'aviso', aviso

    texto, citadas, invalidas, secretos, tokens = guardarrail.ABSTENCION[idioma], [], 0, 0, (None, None)

    if con_evidencia:
        inicio_llm = time.monotonic()
        generador = generacion.redactar(pregunta, idioma, enviados, glosario, modo)
        acumulado, emitido = '', 0
        try:
            while True:
                try:
                    acumulado += next(generador)
                except StopIteration as fin:
                    completado = fin.value
                    break
                if latencias.get('primer_token_ms') is None:
                    latencias['primer_token_ms'] = _ms(inicio)
                emitible = _emitible(acumulado)
                if len(emitible) > emitido:
                    yield 'token', {'texto': emitible[emitido:]}
                    emitido = len(emitible)
        except ErrorLLM as error:
            latencias['total_ms'] = _ms(inicio)
            with conexion() as con:
                _registrar_fallo(con, usuario, pregunta, idioma, modo, latencias, str(error))
            raise
        latencias['llm_ms'] = _ms(inicio_llm)
        tokens = (completado.tokens_entrada, completado.tokens_salida)
        texto, citadas, invalidas = guardarrail.validar_citas(completado.texto, len(enviados))
        # Sin una sola cita válida no hay respaldo: se trata como abstención (RNF1)
        if generacion.SIN_EVIDENCIA in texto or not citadas:
            con_evidencia, texto, citadas = False, guardarrail.ABSTENCION[idioma], []
        texto, secretos = guardarrail.ocultar_secretos(texto)

    latencias['total_ms'] = _ms(inicio)
    fuentes = [_fuente(numero, enviados[numero - 1]) for numero in citadas]
    with conexion() as con:
        consulta_id, respuesta_id = _registrar(
            con,
            usuario=usuario,
            pregunta=pregunta,
            idioma=idioma,
            modo=modo,
            filtros={'proyectos': proyectos, 'tipos': tipos, 'idiomas': idiomas},
            latencias=latencias,
            tokens=tokens,
            texto=texto,
            con_evidencia=con_evidencia,
            restringidos=restringidos,
            invalidas=invalidas,
            secretos=secretos,
            fuentes=fuentes,
        )

    yield (
        'final',
        {
            'consulta_id': consulta_id,
            'respuesta_id': respuesta_id,
            'respuesta': texto,
            'idioma': idioma,
            'con_evidencia': con_evidencia,
            'etiqueta': guardarrail.ETIQUETA[idioma],
            'fuentes': fuentes,
            'aviso_restringido': aviso,
            'citas_invalidas': invalidas,
            'modelo': config().llm_model,
            'latencias': latencias,
        },
    )


def _emitible(acumulado: str) -> str:
    """Lo que ya se puede mostrar: sin la marca de abstención y con los secretos ocultos."""
    limpio = acumulado.strip()
    if generacion.SIN_EVIDENCIA.startswith(limpio) or limpio.startswith(generacion.SIN_EVIDENCIA):
        return ''
    enmascarado, _ = guardarrail.ocultar_secretos(acumulado)
    abierta = enmascarado.find(INICIO_CLAVE)
    if abierta != -1:
        enmascarado = enmascarado[:abierta]
    return enmascarado[: max(0, len(enmascarado) - COLA_RETENIDA)]


def _ms(desde: float) -> int:
    return round((time.monotonic() - desde) * 1000)


def _ids_de_proyectos(con, rutas: list[str]) -> dict[str, int]:
    filas = con.execute('SELECT id, ruta FROM proyecto WHERE ruta = ANY(%s)', [rutas]).fetchall()
    return {fila['ruta']: fila['id'] for fila in filas}


def _fuente(numero: int, fragmento: dict) -> dict:
    dias = (date.today() - fragmento['fecha_modificacion']).days
    return {
        'marca': f'F{numero}',
        'fragmento_id': fragmento['id'],
        'documento_id': fragmento['documento_id'],
        'proyecto': fragmento['proyecto'],
        'documento': fragmento['ruta'],
        'titulo': fragmento['titulo'],
        'seccion': fragmento['seccion'],
        'fecha_modificacion': fragmento['fecha_modificacion'],
        'autor_original': fragmento['autor_original'],
        'ultimo_editor': fragmento['ultimo_editor'],
        'antiguo': dias > config().meses_antiguedad * DIAS_POR_MES,
        'enlace': gitlab_simulado.enlace(fragmento['proyecto_ruta'], fragmento['ruta']),
        'texto': fragmento['texto'],
    }


def _registrar(con, **datos) -> tuple[int, int]:
    """Consulta, respuesta, citas y auditoría en la misma transacción (RNF9)."""
    usuario_id = permisos.registrar_usuario(con, datos['usuario'])
    latencias = datos['latencias']
    consulta_id = con.execute(
        """INSERT INTO consulta (usuario_id, texto, idioma, modo, filtros, latencia_ms,
               latencia_primer_token_ms, latencia_permisos_ms, latencia_recuperacion_ms, latencia_llm_ms,
               modelo, tokens_entrada, tokens_salida)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        [
            usuario_id,
            datos['pregunta'],
            datos['idioma'],
            datos['modo'],
            Jsonb(datos['filtros']),
            latencias['total_ms'],
            latencias.get('primer_token_ms'),
            latencias['permisos_ms'],
            latencias['recuperacion_ms'],
            latencias.get('llm_ms'),
            config().llm_model,
            *datos['tokens'],
        ],
    ).fetchone()['id']
    respuesta_id = con.execute(
        """INSERT INTO respuesta (consulta_id, texto, con_evidencia, aviso_restringido,
               proyectos_restringidos, citas_invalidas, secretos_enmascarados)
           VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        [
            consulta_id,
            datos['texto'],
            datos['con_evidencia'],
            bool(datos['restringidos']),
            datos['restringidos'],
            datos['invalidas'],
            datos['secretos'],
        ],
    ).fetchone()['id']
    for fuente in datos['fuentes']:
        con.execute(
            """INSERT INTO cita (respuesta_id, orden, fragmento_id, documento_id, seccion)
               VALUES (%s, %s, %s, %s, %s)""",
            [
                respuesta_id,
                int(fuente['marca'][1:]),
                fuente['fragmento_id'],
                fuente['documento_id'],
                fuente['seccion'],
            ],
        )
    auditoria.registrar(
        con,
        'consulta',
        usuario_id,
        consulta_id,
        {'con_evidencia': datos['con_evidencia'], 'restringidos': datos['restringidos']},
    )
    return consulta_id, respuesta_id


def _registrar_fallo(
    con, usuario: str, pregunta: str, idioma: str, modo: str, latencias: dict, error: str
) -> None:
    """Una consulta que falló también queda registrada (RNF9), sin respuesta."""
    usuario_id = permisos.registrar_usuario(con, usuario)
    consulta_id = con.execute(
        """INSERT INTO consulta (usuario_id, texto, idioma, modo, latencia_ms, latencia_permisos_ms,
               latencia_recuperacion_ms, modelo)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        [
            usuario_id,
            pregunta,
            idioma,
            modo,
            latencias['total_ms'],
            latencias['permisos_ms'],
            latencias['recuperacion_ms'],
            config().llm_model,
        ],
    ).fetchone()['id']
    auditoria.registrar(con, 'error-llm', usuario_id, consulta_id, {'error': error})
