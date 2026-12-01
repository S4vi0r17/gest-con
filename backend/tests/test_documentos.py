"""Subir un markdown: validación, guardado en el proyecto, historial e indexado."""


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


def test_el_historial_se_escribe_sin_anclas_de_yaml(cliente, entrar, indexado):
    cliente.post(
        '/api/documentos',
        data={'proyecto': 'big-data'},
        files={'archivo': ('nuevo.md', b'# Nuevo\n\nTexto.')},
        headers=entrar('maldana'),
    )

    gitlab = (indexado.carpeta / 'gitlab.yaml').read_text(encoding='utf-8')
    assert '&id' not in gitlab
    assert '*id' not in gitlab
