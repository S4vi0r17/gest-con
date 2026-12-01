"""Ciclo SECI: vacío de conocimiento → borrador con la plantilla → edición humana → publicación e indexado."""

from app.vacios import normalizar

PREGUNTA = 'zentrix quarkplex florbin'
BORRADOR = (
    '# Reinicio de Zentrix\n\n## Propósito\n\n[COMPLETAR: para qué sirve]\n\n'
    '## Pasos\n\n1. [COMPLETAR: comando de reinicio]'
)
COMPLETO = (
    '---\nestado: borrador\ntipo: guia\ntema: zentrix\nidioma: es\n---\n\n# Reinicio de Zentrix\n\n'
    '## Propósito\n\nReiniciar zentrix quarkplex florbin sin cortar el servicio.\n\n'
    '## Pasos\n\n1. Ejecutar `zentrixctl restart`.'
)


def preguntar(cliente, cabecera: dict, pregunta: str = PREGUNTA) -> dict:
    return cliente.post('/api/consultas', json={'pregunta': pregunta}, headers=cabecera).json()


def sin_respuesta(cliente, llm_falso, cabecera: dict, pregunta: str = PREGUNTA) -> dict:
    """Con los embeddings falsos siempre hay algún fragmento parecido: la abstención la da el LLM."""
    respuesta, llm_falso.respuesta = llm_falso.respuesta, 'SIN_EVIDENCIA'
    consulta = preguntar(cliente, cabecera, pregunta)
    llm_falso.respuesta = respuesta
    return consulta


def vacios(cliente, admin: dict) -> list[dict]:
    return cliente.get('/api/admin/sin-evidencia', headers=admin).json()


def redactar(cliente, admin: dict, vacio_id: int, proyecto: str = 'big-data'):
    return cliente.post(f'/api/vacios/{vacio_id}/borrador', json={'proyecto': proyecto}, headers=admin)


def test_normaliza_sin_mayusculas_tildes_ni_signos():
    assert normalizar('¿Cómo   reinicio Zentrix?') == 'como reinicio zentrix'


def test_agrupa_las_preguntas_sin_evidencia_por_texto_normalizado(cliente, entrar, llm_falso):
    sin_respuesta(cliente, llm_falso, entrar('maldana'))
    sin_respuesta(cliente, llm_falso, entrar('hcampos'), '¿Zentrix  QUARKPLEX florbin?')
    preguntar(cliente, entrar('maldana'), 'puerto clientes kafka')

    lista = vacios(cliente, entrar('wvaldiviezo'))

    assert len(lista) == 1
    assert lista[0]['pregunta'] == '¿Zentrix  QUARKPLEX florbin?'
    assert lista[0]['veces'] == 2
    assert lista[0]['idioma'] == 'es'
    assert lista[0]['borrador'] is None
    assert lista[0]['documento'] is None


def test_el_ciclo_completo_hace_que_la_misma_pregunta_se_responda(
    cliente, entrar, llm_falso, indexado, filas
):
    admin = entrar('wvaldiviezo')
    assert sin_respuesta(cliente, llm_falso, entrar('maldana'))['con_evidencia'] is False
    vacio_id = vacios(cliente, admin)[0]['id']

    llm_falso.respuesta = BORRADOR
    generado = redactar(cliente, admin, vacio_id)
    assert generado.status_code == 201
    borrador = generado.json()
    assert borrador['contenido'].startswith('---\nestado: borrador\ntipo: guia\n')
    assert 'idioma: es' in borrador['contenido']
    assert '[COMPLETAR: comando de reinicio]' in borrador['contenido']
    assert borrador['advertencia'] is None
    assert PREGUNTA in llm_falso.llamadas[-1][1]
    assert vacios(cliente, admin)[0]['borrador'] == {'id': borrador['id'], 'estado': 'borrador'}

    rechazado = cliente.post(f'/api/borradores/{borrador["id"]}/publicar', headers=admin)
    assert rechazado.status_code == 422
    assert 'COMPLETAR' in rechazado.json()['detail']

    editado = cliente.put(f'/api/borradores/{borrador["id"]}', json={'contenido': COMPLETO}, headers=admin)
    assert editado.status_code == 200
    publicado = cliente.post(f'/api/borradores/{borrador["id"]}/publicar', headers=admin)
    assert publicado.status_code == 201
    assert publicado.json()['ruta'] == 'reinicio-de-zentrix.md'

    archivo = indexado.carpeta / 'big-data' / 'reinicio-de-zentrix.md'
    assert archivo.read_text(encoding='utf-8').startswith('---\nestado: vigente\n')
    assert 'big-data/reinicio-de-zentrix.md' in (indexado.carpeta / 'gitlab.yaml').read_text(encoding='utf-8')
    resuelto = vacios(cliente, admin)[0]
    assert resuelto['documento']['ruta'] == 'reinicio-de-zentrix.md'
    assert resuelto['borrador']['estado'] == 'publicado'
    reabierto = cliente.get(f'/api/borradores/{borrador["id"]}', headers=admin).json()
    assert reabierto['enlace'] == 'https://gitlab.simulado/big-data/-/blob/main/reinicio-de-zentrix.md'

    llm_falso.respuesta = 'Se reinicia con zentrixctl restart [F1].'
    respondida = preguntar(cliente, entrar('maldana'))
    assert respondida['con_evidencia'] is True
    assert respondida['fuentes'][0]['documento'] == 'reinicio-de-zentrix.md'
    acciones = [fila['accion'] for fila in filas('SELECT accion FROM evento_auditoria ORDER BY id')]
    assert {'borrador-generado', 'borrador-editado', 'borrador-publicado'} <= set(acciones)


def test_advierte_cuando_el_borrador_no_deja_marcadores(cliente, entrar, llm_falso):
    sin_respuesta(cliente, llm_falso, entrar('maldana'))
    admin = entrar('wvaldiviezo')
    llm_falso.respuesta = '# Zentrix\n\n## Pasos\n\n1. Ejecutar zentrixctl restart.'

    borrador = redactar(cliente, admin, vacios(cliente, admin)[0]['id']).json()

    assert 'COMPLETAR' in borrador['advertencia']


def test_redactar_de_nuevo_devuelve_el_borrador_pendiente(cliente, entrar, llm_falso):
    sin_respuesta(cliente, llm_falso, entrar('maldana'))
    admin = entrar('wvaldiviezo')
    llm_falso.respuesta = BORRADOR
    vacio_id = vacios(cliente, admin)[0]['id']

    primero = redactar(cliente, admin, vacio_id).json()
    segundo = redactar(cliente, admin, vacio_id).json()

    assert segundo['id'] == primero['id']
    assert len(llm_falso.llamadas) == 2  # la consulta y un solo borrador


def test_el_ciclo_seci_es_solo_para_el_administrador(cliente, entrar, llm_falso):
    sin_respuesta(cliente, llm_falso, entrar('maldana'))
    vacio_id = vacios(cliente, entrar('wvaldiviezo'))[0]['id']

    assert redactar(cliente, entrar('hasencios'), vacio_id).status_code == 403
    assert (
        cliente.put('/api/borradores/1', json={'contenido': COMPLETO}, headers=entrar('maldana')).status_code
        == 403
    )
    assert cliente.post('/api/borradores/1/publicar', headers=entrar('maldana')).status_code == 403


def test_no_redacta_borrador_de_una_pregunta_con_evidencia(cliente, entrar):
    consulta_id = preguntar(cliente, entrar('maldana'), 'puerto clientes kafka')['consulta_id']

    assert redactar(cliente, entrar('wvaldiviezo'), consulta_id).status_code == 404


def test_publicar_no_pisa_un_documento_existente(cliente, entrar, llm_falso):
    sin_respuesta(cliente, llm_falso, entrar('maldana'))
    admin = entrar('wvaldiviezo')
    llm_falso.respuesta = BORRADOR
    borrador = redactar(cliente, admin, vacios(cliente, admin)[0]['id']).json()
    contenido = COMPLETO.replace('# Reinicio de Zentrix', '# Respaldo HDFS')
    cliente.put(f'/api/borradores/{borrador["id"]}', json={'contenido': contenido}, headers=admin)

    respuesta = cliente.post(f'/api/borradores/{borrador["id"]}/publicar', headers=admin)

    assert respuesta.status_code == 409


def test_editar_valida_el_encabezado_yaml(cliente, entrar, llm_falso):
    sin_respuesta(cliente, llm_falso, entrar('maldana'))
    admin = entrar('wvaldiviezo')
    llm_falso.respuesta = BORRADOR
    borrador = redactar(cliente, admin, vacios(cliente, admin)[0]['id']).json()

    respuesta = cliente.put(
        f'/api/borradores/{borrador["id"]}', json={'contenido': '---\n- lista\n---\n# A'}, headers=admin
    )

    assert respuesta.status_code == 400


def test_si_el_documento_publicado_se_borra_el_vacio_vuelve_a_quedar_abierto(
    cliente, entrar, llm_falso, indexado
):
    sin_respuesta(cliente, llm_falso, entrar('maldana'))
    admin = entrar('wvaldiviezo')
    llm_falso.respuesta = BORRADOR
    borrador = redactar(cliente, admin, vacios(cliente, admin)[0]['id']).json()
    cliente.put(f'/api/borradores/{borrador["id"]}', json={'contenido': COMPLETO}, headers=admin)
    cliente.post(f'/api/borradores/{borrador["id"]}/publicar', headers=admin)

    indexado.borrar('big-data/reinicio-de-zentrix.md')
    cliente.post('/api/admin/reindexar', headers=admin)

    vacio = vacios(cliente, admin)[0]
    assert vacio['documento'] is None
    assert vacio['borrador'] is None
    nuevo = redactar(cliente, admin, vacio['id'])
    assert nuevo.status_code == 201
    assert nuevo.json()['id'] != borrador['id']
