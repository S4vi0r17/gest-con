"""Consulta de punta a punta: permisos, recuperación, generación, guardarraíl, streaming y sesión."""

import yaml

from app.config import config
from app.guardarrail import ABSTENCION, validar_citas
from app.llm import ErrorLLM
from app.recuperacion import fusionar

PREGUNTA_VM = 'openstack flavor quota tenant floating'


def preguntar(cliente, cabecera: dict, pregunta: str, **extra):
    return cliente.post('/api/consultas', json={'pregunta': pregunta, **extra}, headers=cabecera)


def prompts(llm_falso) -> str:
    return '\n'.join(usuario for _, usuario in llm_falso.llamadas)


def test_fusiona_rankings_con_rrf():
    assert fusionar([[1, 2, 3], [3, 1]]) == [1, 3, 2]


def test_separa_citas_agrupadas_y_quita_las_que_no_se_enviaron():
    texto, validas, invalidas = validar_citas('Puerto 9093 [F1, F2]. Otro dato [F9].', enviados=6)

    assert texto == 'Puerto 9093 [F1] [F2]. Otro dato .'
    assert validas == [1, 2]
    assert invalidas == 1


def test_responde_con_citas_y_los_metadatos_de_la_fuente(cliente, entrar, llm_falso):
    llm_falso.respuesta = 'Los clientes usan el puerto 9093 [F1].'

    respuesta = preguntar(cliente, entrar('maldana'), 'puerto clientes kafka SASL_SSL').json()

    assert respuesta['con_evidencia'] is True
    assert respuesta['respuesta'] == 'Los clientes usan el puerto 9093 [F1].'
    assert respuesta['etiqueta'] == 'Respuesta generada por IA; verifique la fuente.'
    fuente = respuesta['fuentes'][0]
    assert fuente['marca'] == 'F1'
    assert {'autor_original', 'ultimo_editor', 'fecha_modificacion', 'seccion', 'enlace'} <= set(fuente)
    assert fuente['enlace'].startswith('https://gitlab.simulado/')


def test_nunca_envia_al_llm_fragmentos_de_proyectos_sin_permiso(cliente, entrar, llm_falso):
    respuesta = preguntar(cliente, entrar('maldana'), PREGUNTA_VM)

    assert 'aprovisionamiento-vm.md' not in prompts(llm_falso)
    assert 'Nube privada' not in prompts(llm_falso)
    assert 'openstack server create' not in respuesta.text
    assert respuesta.json()['aviso_restringido']['proyectos'] == ['Nube privada']


def test_quien_tiene_permiso_recibe_la_fuente_sin_aviso(cliente, entrar, llm_falso):
    respuesta = preguntar(cliente, entrar('ebenites'), PREGUNTA_VM).json()

    assert 'aprovisionamiento-vm.md' in prompts(llm_falso)
    assert respuesta['aviso_restringido'] is None


def test_un_permiso_revocado_rige_desde_la_siguiente_consulta(cliente, entrar, llm_falso, indexado):
    cabecera = entrar('ebenites')
    preguntar(cliente, cabecera, PREGUNTA_VM)
    assert 'aprovisionamiento-vm.md' in prompts(llm_falso)

    archivo = indexado.carpeta / 'gitlab.yaml'
    gitlab = yaml.safe_load(archivo.read_text(encoding='utf-8'))
    gitlab['usuarios']['ebenites']['proyectos'].remove('nube-privada')
    archivo.write_text(yaml.safe_dump(gitlab, sort_keys=False), encoding='utf-8')
    llm_falso.llamadas.clear()

    respuesta = preguntar(cliente, cabecera, PREGUNTA_VM).json()

    assert 'aprovisionamiento-vm.md' not in prompts(llm_falso)
    assert respuesta['aviso_restringido']['proyectos'] == ['Nube privada']


def test_nunca_envia_un_documento_reemplazado(cliente, entrar, llm_falso):
    preguntar(
        cliente, entrar('maldana'), 'instalación kafka 2.8 zookeeper connect 2181 puertos clientes 9091'
    )

    assert llm_falso.llamadas
    assert 'kafka-instalacion-zookeeper.md' not in prompts(llm_falso)


def test_el_prompt_nunca_lleva_un_secreto(cliente, entrar, llm_falso):
    preguntar(cliente, entrar('maldana'), 'configuración destino respaldo bucket aws_access_key_id endpoint')

    assert '[SECRETO OCULTO]' in prompts(llm_falso)
    assert 'AKIAQ3EGFAKE5KEY9XYZ' not in prompts(llm_falso)


def test_oculta_un_secreto_que_escriba_el_llm(cliente, entrar, llm_falso, filas):
    llm_falso.respuesta = 'Usa el token glpat-Fk3x9TqLm2Vb7Rw8Zp1N [F1].'

    respuesta = preguntar(cliente, entrar('hasencios'), 'snapshot manual script gitlab').json()

    assert 'glpat-Fk3x9TqLm2Vb7Rw8Zp1N' not in respuesta['respuesta']
    assert filas('SELECT secretos_enmascarados FROM respuesta')[0]['secretos_enmascarados'] == 1


def test_el_streaming_no_deja_ver_una_clave_privada_a_medio_escribir(cliente, entrar, llm_falso):
    cuerpo_clave = ' '.join(
        ['MIIEpAIBAAKCAQEAu1SU1LfVLPHCozMxH2Mo4lgOEePzNm0tRgeLezV6ffAt0gunVTLw7onLRnrq0'] * 4
    )
    clave = f'-----BEGIN RSA PRIVATE KEY----- {cuerpo_clave} -----END RSA PRIVATE KEY-----'
    llm_falso.respuesta = f'La clave es {clave} y nada más [F1].'

    with cliente.stream(
        'POST',
        '/api/consultas/stream',
        json={'pregunta': 'snapshot manual script gitlab'},
        headers=entrar('hasencios'),
    ) as respuesta:
        cuerpo = ''.join(respuesta.iter_text())

    assert 'MIIEpAIBAAKCAQEA' not in cuerpo
    assert '[SECRETO OCULTO]' in cuerpo


def test_un_proyecto_autorizado_sin_indexar_no_rompe_la_consulta(cliente, entrar, llm_falso, monkeypatch):
    from app import consulta

    monkeypatch.setattr(consulta, '_ids_de_proyectos', lambda con, rutas: {})

    respuesta = preguntar(cliente, entrar('maldana'), PREGUNTA_VM, proyectos=['big-data'])

    assert respuesta.status_code == 200
    assert respuesta.json()['con_evidencia'] is False


def test_se_abstiene_sin_llamar_al_llm_si_no_hay_evidencia(cliente, entrar, llm_falso, monkeypatch):
    monkeypatch.setattr(config(), 'umbral_evidencia', 0.99)

    respuesta = preguntar(cliente, entrar('maldana'), 'puerto clientes kafka').json()

    assert respuesta['con_evidencia'] is False
    assert respuesta['respuesta'] == ABSTENCION['es']
    assert respuesta['fuentes'] == []
    assert llm_falso.llamadas == []


def test_se_abstiene_si_el_llm_dice_que_no_hay_evidencia(cliente, entrar, llm_falso):
    llm_falso.respuesta = 'SIN_EVIDENCIA'

    respuesta = preguntar(cliente, entrar('ebenites'), 'kafka ports for clients').json()

    assert respuesta['con_evidencia'] is False
    assert respuesta['respuesta'] == ABSTENCION['en']


def test_una_respuesta_sin_citas_validas_es_una_abstencion(cliente, entrar, llm_falso):
    llm_falso.respuesta = 'El puerto es 9093 [F9].'

    respuesta = preguntar(cliente, entrar('maldana'), 'puerto clientes kafka').json()

    assert respuesta['con_evidencia'] is False
    assert respuesta['citas_invalidas'] == 1


def test_responde_en_el_idioma_de_la_pregunta(cliente, entrar, llm_falso):
    respuesta = preguntar(cliente, entrar('ebenites'), '¿Qué puerto usan los clientes de Kafka?').json()

    assert respuesta['idioma'] == 'es'
    assert 'Responde en español' in llm_falso.llamadas[0][0]


def test_registra_la_consulta_la_respuesta_y_sus_citas(cliente, entrar, llm_falso, filas):
    preguntar(cliente, entrar('maldana'), 'puerto clientes kafka SASL_SSL')

    consulta = filas('SELECT * FROM consulta')[0]
    assert consulta['latencia_ms'] is not None
    assert consulta['modelo']
    assert consulta['tokens_entrada'] == 100
    assert filas('SELECT con_evidencia FROM respuesta') == [{'con_evidencia': True}]
    assert filas('SELECT orden FROM cita') == [{'orden': 1}]
    assert {e['accion'] for e in filas('SELECT accion FROM evento_auditoria')} == {'login', 'consulta'}


def test_si_el_llm_falla_responde_503_y_la_consulta_queda_registrada(cliente, entrar, llm_falso, filas):
    llm_falso.error = ErrorLLM('El servicio de IA no responde. Intenta de nuevo en unos segundos.')

    respuesta = preguntar(cliente, entrar('maldana'), 'puerto clientes kafka')

    assert respuesta.status_code == 503
    assert respuesta.json()['detail'].startswith('El servicio de IA no responde')
    assert len(filas('SELECT id FROM consulta')) == 1
    assert filas("SELECT accion FROM evento_auditoria WHERE accion = 'error-llm'")


def test_rechaza_usuarios_y_tokens_que_no_son_validos(cliente, entrar):
    assert cliente.post('/api/auth/login', json={'usuario': 'nadie'}).status_code == 401
    assert preguntar(cliente, {}, 'puerto kafka').status_code == 401
    falso = {'authorization': entrar('maldana')['authorization'].replace('maldana', 'ebenites')}
    assert preguntar(cliente, falso, 'puerto kafka').status_code == 401


def test_valida_la_pregunta_y_el_filtro_de_proyecto(cliente, entrar):
    cabecera = entrar('maldana')

    assert preguntar(cliente, cabecera, '   ').status_code == 422
    assert preguntar(cliente, cabecera, 'puerto kafka', proyectos=['nube-privada']).status_code == 403


def test_filtra_por_proyecto_tipo_e_idioma(cliente, entrar, llm_falso):
    filtros = {'tipos': ['estado-proyecto'], 'idiomas': ['en']}
    preguntar(cliente, entrar('ebenites'), 'status progress blockers workstream', **filtros)

    enviados = prompts(llm_falso)
    assert 'status-2026-11.md' in enviados
    assert 'estado-2026-11.md' not in enviados


def test_el_streaming_emite_meta_texto_y_final(cliente, entrar, llm_falso):
    llm_falso.respuesta = 'Los clientes usan el puerto 9093 con SASL_SSL según la configuración vigente [F1].'

    with cliente.stream(
        'POST', '/api/consultas/stream', json={'pregunta': 'puerto clientes kafka'}, headers=entrar('maldana')
    ) as respuesta:
        cuerpo = ''.join(respuesta.iter_text())

    eventos = [linea.removeprefix('event: ') for linea in cuerpo.splitlines() if linea.startswith('event: ')]
    assert eventos[0] == 'meta'
    assert 'token' in eventos
    assert eventos[-1] == 'final'
    assert '"con_evidencia": true' in cuerpo


def test_el_streaming_no_muestra_la_marca_de_abstencion(cliente, entrar, llm_falso):
    llm_falso.respuesta = 'SIN_EVIDENCIA'

    with cliente.stream(
        'POST', '/api/consultas/stream', json={'pregunta': 'puerto clientes kafka'}, headers=entrar('maldana')
    ) as respuesta:
        cuerpo = ''.join(respuesta.iter_text())

    assert 'event: token' not in cuerpo
    assert '"con_evidencia": false' in cuerpo


def test_el_streaming_avisa_un_fallo_del_llm_como_evento(cliente, entrar, llm_falso):
    llm_falso.error = ErrorLLM('El servicio de IA no responde. Intenta de nuevo en unos segundos.')

    with cliente.stream(
        'POST', '/api/consultas/stream', json={'pregunta': 'puerto clientes kafka'}, headers=entrar('maldana')
    ) as respuesta:
        cuerpo = ''.join(respuesta.iter_text())

    assert 'event: error' in cuerpo
    assert 'El servicio de IA no responde' in cuerpo


def test_acepta_un_usuario_con_puntos_en_el_nombre(monkeypatch):
    from app.rutas import auth

    monkeypatch.setattr(auth.proveedor, 'usuario', lambda usuario: {'usuario': usuario})
    token = f'ana.paz.{auth._firma("ana.paz")}'

    assert auth.usuario_actual(f'Bearer {token}') == 'ana.paz'
