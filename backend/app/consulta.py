"""Flujo de consulta del diseño, en su orden: permisos, recuperación, detección restringida, LLM,
guardarraíl y registro. El contenido no autorizado nunca llega al LLM ni al cliente."""

import time
from datetime import date

from psycopg.types.json import Jsonb

from . import auditoria, generacion, guardarrail, permisos, recuperacion
from .config import config
from .db import conexion
from .indexacion import detectar_idioma
from .llm import ErrorLLM


class SinPermiso(Exception):
    """El usuario pidió filtrar por un proyecto que no puede leer."""


def consultar(usuario: str, pregunta: str, proyecto: str | None = None) -> dict:
    inicio = time.monotonic()
    perfil = permisos.proveedor.usuario(usuario) or {}
    autorizados = permisos.proveedor.proyectos_autorizados(usuario)
    if proyecto and proyecto not in autorizados:
        raise SinPermiso(proyecto)
    latencias = {'permisos_ms': _ms(inicio)}
    idioma = detectar_idioma(pregunta, perfil.get('idioma', 'es'))

    with conexion() as con:
        ids = _ids_de_proyectos(con, autorizados)
        busqueda = [ids[proyecto]] if proyecto else list(ids.values())

        inicio_recuperacion = time.monotonic()
        resultado = recuperacion.buscar(con, pregunta, busqueda)
        restringidos = recuperacion.proyectos_restringidos(con, resultado.vector, list(ids.values()))
        latencias['recuperacion_ms'] = _ms(inicio_recuperacion)

        enviados = resultado.fragmentos[: config().top_k_llm]
        con_evidencia = bool(enviados) and resultado.mejor_similitud >= config().umbral_evidencia
        texto, citadas, invalidas, secretos, tokens = guardarrail.ABSTENCION[idioma], [], 0, 0, (None, None)

        if con_evidencia:
            inicio_llm = time.monotonic()
            try:
                completado = generacion.redactar(pregunta, idioma, enviados, resultado.glosario)
            except ErrorLLM as error:
                latencias['total_ms'] = _ms(inicio)
                _registrar_fallo(con, usuario, pregunta, idioma, latencias, str(error))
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
        aviso = (
            {
                'proyectos': restringidos,
                'mensaje': guardarrail.AVISO_RESTRINGIDO[idioma].format(proyectos=', '.join(restringidos)),
            }
            if restringidos
            else None
        )
        consulta_id, respuesta_id = _registrar(
            con,
            usuario=usuario,
            pregunta=pregunta,
            idioma=idioma,
            proyecto=proyecto,
            latencias=latencias,
            tokens=tokens,
            texto=texto,
            con_evidencia=con_evidencia,
            restringidos=restringidos,
            invalidas=invalidas,
            secretos=secretos,
            fuentes=fuentes,
        )

    return {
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
    }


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
        'antiguo': dias > config().meses_antiguedad * 30.44,
        'enlace': f'https://gitlab.simulado/{fragmento["proyecto_ruta"]}/-/blob/main/{fragmento["ruta"]}',
        'texto': fragmento['texto'],
    }


def _registrar(con, **datos) -> tuple[int, int]:
    """Consulta, respuesta, citas y auditoría en la misma transacción (RNF9)."""
    usuario_id = permisos.registrar_usuario(con, datos['usuario'])
    latencias = datos['latencias']
    consulta_id = con.execute(
        """INSERT INTO consulta (usuario_id, texto, idioma, filtros, latencia_ms, latencia_permisos_ms,
               latencia_recuperacion_ms, latencia_llm_ms, modelo, tokens_entrada, tokens_salida)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        [
            usuario_id,
            datos['pregunta'],
            datos['idioma'],
            Jsonb({'proyecto': datos['proyecto']}),
            latencias['total_ms'],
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


def _registrar_fallo(con, usuario: str, pregunta: str, idioma: str, latencias: dict, error: str) -> None:
    """Una consulta que falló también queda registrada (RNF9), sin respuesta."""
    usuario_id = permisos.registrar_usuario(con, usuario)
    consulta_id = con.execute(
        """INSERT INTO consulta (usuario_id, texto, idioma, latencia_ms, latencia_permisos_ms,
               latencia_recuperacion_ms, modelo)
           VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        [
            usuario_id,
            pregunta,
            idioma,
            latencias['total_ms'],
            latencias['permisos_ms'],
            latencias['recuperacion_ms'],
            config().llm_model,
        ],
    ).fetchone()['id']
    auditoria.registrar(con, 'error-llm', usuario_id, consulta_id, {'error': error})
    con.commit()
