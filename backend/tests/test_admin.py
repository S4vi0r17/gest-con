"""Panel del administrador: indexación, hallazgos, reportes, métricas y reindexado (RF10)."""

import pytest

SECCIONES = ('estado', 'hallazgos', 'reportes', 'metricas', 'sin-evidencia')


def preguntar(cliente, cabecera: dict, pregunta: str) -> dict:
    return cliente.post('/api/consultas', json={'pregunta': pregunta}, headers=cabecera).json()


@pytest.mark.parametrize('seccion', SECCIONES)
def test_el_panel_es_solo_para_el_administrador(cliente, entrar, seccion):
    assert cliente.get(f'/api/admin/{seccion}', headers=entrar('maldana')).status_code == 403
    assert cliente.get(f'/api/admin/{seccion}', headers=entrar('ebenites')).status_code == 403
    assert cliente.get(f'/api/admin/{seccion}', headers=entrar('wvaldiviezo')).status_code == 200


def test_reindexar_es_solo_para_el_administrador(cliente, entrar):
    assert cliente.post('/api/admin/reindexar', headers=entrar('hasencios')).status_code == 403


def test_estado_muestra_las_ultimas_indexaciones_y_cada_proyecto(cliente, entrar):
    estado = cliente.get('/api/admin/estado', headers=entrar('wvaldiviezo')).json()

    ultima = estado['ejecuciones'][0]
    assert ultima['estado'] == 'ok'
    assert ultima['documentos_leidos'] == 21
    big_data = next(p for p in estado['proyectos'] if p['ruta'] == 'big-data')
    assert big_data['vigentes'] == 10
    assert big_data['excluidos'] == 1
    assert big_data['fragmentos'] > 0


def test_hallazgos_muestran_documento_y_lider_sin_el_secreto(cliente, entrar):
    respuesta = cliente.get('/api/admin/hallazgos', headers=entrar('wvaldiviezo'))

    hallazgos = respuesta.json()
    assert len(hallazgos) == 4
    assert {(h['documento'], h['tipo'], h['notificado_a']) for h in hallazgos} >= {
        ('respaldo-hdfs.md', 'aws-access-key', 'rquispe'),
        ('politica-snapshots.md', 'gitlab-token', 'cparedes'),
    }
    assert 'AKIAQ3EGFAKE5KEY9XYZ' not in respuesta.text
    assert 'glpat-Fk3x9TqLm2Vb7Rw8Zp1N' not in respuesta.text


def test_reportes_muestran_quien_reporto_y_por_que(cliente, entrar):
    cabecera = entrar('maldana')
    documento_id = preguntar(cliente, cabecera, 'puerto clientes kafka')['fuentes'][0]['documento_id']
    cliente.post(
        f'/api/documentos/{documento_id}/reportes', json={'motivo': 'Puerto viejo'}, headers=cabecera
    )

    reportes = cliente.get('/api/admin/reportes', headers=entrar('wvaldiviezo')).json()

    assert len(reportes) == 1
    assert reportes[0]['usuario'] == 'maldana'
    assert reportes[0]['motivo'] == 'Puerto viejo'
    assert reportes[0]['estado'] == 'abierto'
    assert reportes[0]['proyecto'] == 'Big Data'


def test_metricas_en_total_y_por_idioma(cliente, entrar, llm_falso):
    cabecera = entrar('maldana')
    con_evidencia = preguntar(cliente, cabecera, '¿Qué puerto usan los clientes de Kafka?')
    llm_falso.respuesta = 'SIN_EVIDENCIA'
    preguntar(cliente, cabecera, 'zentrix quarkplex florbin')
    llm_falso.respuesta = 'Respuesta de prueba [F1].'
    preguntar(cliente, entrar('ebenites'), 'Which port do Kafka clients use?')
    cliente.post(
        f'/api/respuestas/{con_evidencia["respuesta_id"]}/valoracion', json={'puntaje': 4}, headers=cabecera
    )

    metricas = cliente.get('/api/admin/metricas', headers=entrar('wvaldiviezo')).json()

    total = metricas['total']
    assert total['consultas'] == 3
    assert total['con_evidencia'] == pytest.approx(2 / 3)
    assert total['valoracion'] == 4
    assert total['valoraciones'] == 1
    assert total['citas_validas'] == 1
    assert total['latencia_p95_ms'] >= 0
    por_idioma = {fila['idioma']: fila for fila in metricas['por_idioma']}
    assert por_idioma['es']['consultas'] == 2
    assert por_idioma['es']['con_evidencia'] == 0.5
    assert por_idioma['en']['consultas'] == 1


def test_metricas_sin_consultas_no_fallan(cliente, entrar):
    metricas = cliente.get('/api/admin/metricas', headers=entrar('wvaldiviezo')).json()

    assert metricas['total']['consultas'] == 0
    assert metricas['total']['con_evidencia'] is None
    assert metricas['por_idioma'] == []


def test_reindexar_desde_el_panel_registra_la_ejecucion(cliente, entrar, filas):
    respuesta = cliente.post('/api/admin/reindexar', headers=entrar('wvaldiviezo'))

    assert respuesta.status_code == 200
    assert respuesta.json()['documentos_cambiados'] == 0
    assert filas('SELECT origen FROM ejecucion_indexacion ORDER BY id DESC LIMIT 1') == [{'origen': 'manual'}]
    assert filas("SELECT accion FROM evento_auditoria WHERE accion = 'reindexado'") == [
        {'accion': 'reindexado'}
    ]
