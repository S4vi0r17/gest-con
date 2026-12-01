"""Estado del proyecto (CU3) y ruta de lectura (CU4)."""

from app.llm import ErrorLLM

ESTADO = {'pregunta': 'Estado y bloqueos del proyecto', 'modo': 'estado-proyecto'}


def ruta_de_lectura(cliente, cabecera: dict, proyecto: str = 'big-data'):
    return cliente.get(f'/api/proyectos/{proyecto}/ruta-lectura', headers=cabecera)


def test_estado_del_proyecto_resume_sus_documentos_de_estado_del_mas_reciente(
    cliente, entrar, llm_falso, filas
):
    respuesta = cliente.post(
        '/api/consultas', json=ESTADO | {'proyectos': ['big-data']}, headers=entrar('hcampos')
    ).json()

    prompt = llm_falso.llamadas[-1][1]
    assert prompt.index('estado-2026-11.md') < prompt.index('estado-2026-10.md')
    assert 'documento: kafka' not in prompt
    assert 'estado' in llm_falso.llamadas[-1][0].lower()
    assert respuesta['con_evidencia'] is True
    assert filas('SELECT modo FROM consulta') == [{'modo': 'estado-proyecto'}]


def test_estado_de_un_proyecto_sin_documentos_de_estado_se_abstiene_y_no_es_un_vacio(
    cliente, entrar, llm_falso
):
    respuesta = cliente.post(
        '/api/consultas', json=ESTADO | {'proyectos': ['glosario']}, headers=entrar('hcampos')
    ).json()

    assert respuesta['con_evidencia'] is False
    assert llm_falso.llamadas == []
    assert cliente.get('/api/admin/sin-evidencia', headers=entrar('wvaldiviezo')).json() == []


def test_estado_de_un_proyecto_sin_permiso_es_403(cliente, entrar):
    respuesta = cliente.post(
        '/api/consultas', json=ESTADO | {'proyectos': ['nube-privada']}, headers=entrar('hcampos')
    )

    assert respuesta.status_code == 403


def test_ruta_de_lectura_va_de_la_introduccion_a_la_referencia(cliente, entrar, llm_falso):
    llm_falso.respuesta = '1. Presenta el proyecto.\n2. Primer procedimiento.'

    ruta = ruta_de_lectura(cliente, entrar('maldana')).json()

    documentos = ruta['documentos']
    rutas = [d['ruta'] for d in documentos]
    tipos = [d['tipo'] for d in documentos]
    assert rutas[0] == 'README.md'
    assert tipos.index('referencia') > max(i for i, tipo in enumerate(tipos) if tipo == 'guia')
    assert rutas[-1] == 'estado-2026-11.md'
    assert 'estado-2026-10.md' not in rutas
    assert 'kafka-instalacion-zookeeper.md' not in rutas
    assert documentos[0]['justificacion'] == 'Presenta el proyecto.'
    assert documentos[1]['justificacion'] == 'Primer procedimiento.'
    assert documentos[2]['justificacion'] is None
    assert ruta['justificada'] is True
    assert documentos[0]['enlace'] == 'https://gitlab.simulado/big-data/-/blob/main/README.md'


def test_ruta_de_lectura_pone_primero_lo_mas_citado_de_cada_tipo(cliente, entrar):
    cabecera = entrar('maldana')
    citado = cliente.post(
        '/api/consultas', json={'pregunta': 'restaurar respaldo hdfs distcp snapshot'}, headers=cabecera
    ).json()['fuentes'][0]['documento']

    rutas = [d['ruta'] for d in ruta_de_lectura(cliente, cabecera).json()['documentos']]

    assert citado == 'respaldo-hdfs.md'
    assert rutas[1] == 'respaldo-hdfs.md'


def test_ruta_de_lectura_sin_llm_igual_muestra_el_orden(cliente, entrar, llm_falso):
    llm_falso.error = ErrorLLM('El servicio de IA no responde.')

    respuesta = ruta_de_lectura(cliente, entrar('maldana'))

    assert respuesta.status_code == 200
    assert respuesta.json()['justificada'] is False
    assert respuesta.json()['documentos'][0]['ruta'] == 'README.md'


def test_ruta_de_lectura_de_un_proyecto_sin_permiso_es_403(cliente, entrar):
    assert ruta_de_lectura(cliente, entrar('maldana'), 'nube-privada').status_code == 403
