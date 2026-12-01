from app.db import conexion


def consultar(sql: str, parametros=None) -> list[dict]:
    with conexion() as con:
        return con.execute(sql, parametros).fetchall()


def respuesta_de(cliente, cabecera: dict) -> dict:
    return cliente.post('/api/consultas', json={'pregunta': 'puerto clientes kafka'}, headers=cabecera).json()


def test_valorar_una_respuesta_y_cambiar_el_puntaje(cliente, entrar):
    cabecera = entrar('maldana')
    respuesta_id = respuesta_de(cliente, cabecera)['respuesta_id']

    cliente.post(f'/api/respuestas/{respuesta_id}/valoracion', json={'puntaje': 2}, headers=cabecera)
    cliente.post(f'/api/respuestas/{respuesta_id}/valoracion', json={'puntaje': 5}, headers=cabecera)

    assert consultar('SELECT puntaje FROM valoracion') == [{'puntaje': 5}]


def test_no_se_valora_la_respuesta_de_otro_ni_fuera_de_rango(cliente, entrar):
    respuesta_id = respuesta_de(cliente, entrar('maldana'))['respuesta_id']

    ajena = cliente.post(
        f'/api/respuestas/{respuesta_id}/valoracion', json={'puntaje': 4}, headers=entrar('hcampos')
    )
    fuera = cliente.post(
        f'/api/respuestas/{respuesta_id}/valoracion', json={'puntaje': 6}, headers=entrar('maldana')
    )

    assert ajena.status_code == 404
    assert fuera.status_code == 422


def test_reportar_un_documento_desactualizado(cliente, entrar):
    cabecera = entrar('maldana')
    documento_id = respuesta_de(cliente, cabecera)['fuentes'][0]['documento_id']

    respuesta = cliente.post(
        f'/api/documentos/{documento_id}/reportes', json={'motivo': 'Puerto viejo'}, headers=cabecera
    )

    assert respuesta.status_code == 201
    assert consultar('SELECT motivo, estado FROM reporte_obsoleto') == [
        {'motivo': 'Puerto viejo', 'estado': 'abierto'}
    ]


def test_no_se_reporta_un_documento_de_un_proyecto_sin_permiso(cliente, entrar):
    documento_id = consultar(
        "SELECT d.id FROM documento d JOIN proyecto p ON p.id = d.proyecto_id WHERE p.ruta = 'nube-privada'"
    )[0]['id']

    respuesta = cliente.post(f'/api/documentos/{documento_id}/reportes', json={}, headers=entrar('maldana'))

    assert respuesta.status_code == 404


def test_subir_un_markdown_lo_indexa_y_anota_el_historial(cliente, entrar, indexado):
    archivo = (
        'Guía de Hive.md',
        '# Guía de Hive\n\n## Conexión\n\nHiveServer2 usa el puerto 10000.'.encode(),
    )

    respuesta = cliente.post(
        '/api/documentos',
        data={'proyecto': 'big-data'},
        files={'archivo': archivo},
        headers=entrar('maldana'),
    )

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos['ruta'] == 'guia-de-hive.md'
    assert datos['nuevo'] is True
    assert datos['fragmentos'] == 1
    assert (indexado.carpeta / 'big-data' / 'guia-de-hive.md').exists()
    gitlab = (indexado.carpeta / 'gitlab.yaml').read_text(encoding='utf-8')
    assert 'big-data/guia-de-hive.md' in gitlab
    assert gitlab.startswith('# GitLab simulado')
    assert 'proyectos: [big-data, glosario]' in gitlab


def test_subir_valida_el_archivo_y_el_proyecto(cliente, entrar):
    cabecera = entrar('maldana')

    def subir(proyecto: str, nombre: str, contenido: bytes):
        return cliente.post(
            '/api/documentos',
            data={'proyecto': proyecto},
            files={'archivo': (nombre, contenido)},
            headers=cabecera,
        )

    assert subir('nube-privada', 'a.md', b'# A').status_code == 403
    assert subir('big-data', 'a.txt', b'# A').status_code == 400
    assert subir('big-data', 'a.md', b'\xff\xfe').status_code == 400
    assert subir('big-data', 'a.md', b'---\n- no es un diccionario\n---\n# A').status_code == 400
    assert subir('big-data', 'a.md', b'x' * (512 * 1024 + 1)).status_code == 413


def test_lista_usuarios_de_prueba_y_proyectos_autorizados(cliente, entrar):
    usuarios = cliente.get('/api/auth/usuarios').json()
    proyectos = cliente.get('/api/proyectos', headers=entrar('maldana')).json()

    assert {u['usuario'] for u in usuarios} == {'maldana', 'hasencios', 'ebenites', 'hcampos', 'wvaldiviezo'}
    assert [p['ruta'] for p in proyectos] == ['big-data', 'glosario']
