import pytest

from app.db import conexion
from app.indexacion import MAX_CARACTERES, cortar, leer_encabezado, reindexar


def consultar(sql: str, parametros=None) -> list[dict]:
    with conexion() as con:
        return con.execute(sql, parametros).fetchall()


def test_lee_el_encabezado_y_la_linea_donde_empieza_el_cuerpo():
    encabezado, cuerpo, linea = leer_encabezado('---\ntipo: guia\nestado: vigente\n---\n# Título\n')

    assert encabezado == {'tipo': 'guia', 'estado': 'vigente'}
    assert cuerpo == '# Título\n'
    assert linea == 5


def test_corta_por_encabezados_con_la_ruta_de_titulos():
    fragmentos = cortar('# Kafka\n\nIntro.\n\n## Puertos\n\nUsa 9093.\n\n### Firewall\n\nCerrado el 9092.')

    assert [f['seccion'] for f in fragmentos] == ['Kafka', 'Kafka > Puertos', 'Kafka > Puertos > Firewall']
    assert [f['linea'] for f in fragmentos] == [1, 5, 9]


def test_no_corta_dentro_de_un_bloque_de_codigo():
    fragmentos = cortar('# Guía\n\n```bash\n# esto es un comentario\nls\n```')

    assert len(fragmentos) == 1
    assert '# esto es un comentario' in fragmentos[0]['texto']


def test_divide_una_seccion_larga_con_solape():
    parrafos = [f'Párrafo {numero} ' + 'palabra ' * 60 for numero in range(12)]

    primero, segundo, *_ = cortar('# Larga\n\n' + '\n\n'.join(parrafos))

    assert len(primero['texto']) <= MAX_CARACTERES
    assert segundo['texto'].startswith(' '.join(primero['texto'].split()[-40:]))


def test_indexa_el_corpus_y_excluye_el_documento_reemplazado(corpus):
    resumen = reindexar(corpus=corpus.carpeta)

    assert resumen['documentos_leidos'] == 21
    assert resumen['documentos_excluidos'] == 1
    reemplazado = consultar(
        """SELECT d.estado, count(f.id) AS fragmentos FROM documento d
           LEFT JOIN fragmento f ON f.documento_id = d.id
           WHERE d.ruta = 'kafka-instalacion-zookeeper.md' GROUP BY d.estado"""
    )
    assert reemplazado == [{'estado': 'reemplazado', 'fragmentos': 0}]


def test_ningun_fragmento_guarda_un_secreto(corpus):
    reindexar(corpus=corpus.carpeta)

    textos = ' '.join(f['texto'] for f in consultar('SELECT texto FROM fragmento'))
    for secreto in (
        'AKIAQ3EGFAKE5KEY9XYZ',
        'glpat-Fk3x9TqLm2Vb7Rw8Zp1N',
        'Nub3Priv#Ficticia2026',
        'fK8sV2qLm9X',
    ):
        assert secreto not in textos
    hallazgos = consultar(
        """SELECT p.ruta AS proyecto, h.tipo, h.notificado_a, h.fragmento_id FROM hallazgo_secreto h
           JOIN documento d ON d.id = h.documento_id JOIN proyecto p ON p.id = d.proyecto_id ORDER BY h.id"""
    )
    assert {(h['proyecto'], h['tipo'], h['notificado_a']) for h in hallazgos} == {
        ('big-data', 'aws-access-key', 'rquispe'),
        ('big-data', 'clave-asignada', 'rquispe'),
        ('almacenamiento', 'gitlab-token', 'cparedes'),
        ('nube-privada', 'clave-asignada', 'lmendoza'),
    }
    assert all(h['fragmento_id'] for h in hallazgos)


def test_una_segunda_corrida_no_reprocesa_nada(corpus):
    reindexar(corpus=corpus.carpeta)

    resumen = reindexar(corpus=corpus.carpeta)

    assert resumen['documentos_cambiados'] == 0
    assert resumen['fragmentos_creados'] == 0


def test_crear_modificar_y_borrar_un_archivo_actualiza_el_indice(corpus):
    reindexar(corpus=corpus.carpeta)

    corpus.escribir('big-data/nuevo.md', '# Nuevo\n\n## Uso\n\nEl puerto de prueba es 7777.')
    assert reindexar(corpus=corpus.carpeta)['documentos_cambiados'] == 1
    assert consultar("SELECT texto FROM fragmento WHERE texto LIKE '%%7777%%'")

    corpus.escribir('big-data/nuevo.md', '# Nuevo\n\n## Uso\n\nEl puerto de prueba es 8888.')
    assert reindexar(corpus=corpus.carpeta)['documentos_cambiados'] == 1
    assert not consultar("SELECT texto FROM fragmento WHERE texto LIKE '%%7777%%'")
    assert consultar("SELECT texto FROM fragmento WHERE texto LIKE '%%8888%%'")

    corpus.borrar('big-data/nuevo.md')
    assert reindexar(corpus=corpus.carpeta)['documentos_borrados'] == 1
    assert not consultar("SELECT id FROM documento WHERE ruta = 'nuevo.md'")
    assert not consultar("SELECT texto FROM fragmento WHERE texto LIKE '%%8888%%'")


def test_un_documento_sin_encabezado_es_vigente_y_tiene_historial(corpus):
    reindexar(corpus=corpus.carpeta)

    documento = consultar("SELECT * FROM documento WHERE ruta = 'spark-tuning.md'")[0]

    assert documento['estado'] == 'vigente'
    assert documento['tiene_encabezado'] is False
    assert documento['idioma'] == 'en'
    assert documento['autor_original'] == 'dlee'
    assert str(documento['fecha_modificacion']) == '2025-06-03'


def test_detecta_el_idioma_de_cada_fragmento_en_un_documento_mixto(corpus):
    reindexar(corpus=corpus.carpeta)

    idiomas = consultar(
        """SELECT f.seccion, f.idioma FROM fragmento f JOIN documento d ON d.id = f.documento_id
           WHERE d.ruta = 'troubleshooting-yarn.md'"""
    )

    por_seccion = {f['seccion'].split(' > ')[-1]: f['idioma'] for f in idiomas}
    assert por_seccion['Container killed por memoria'] == 'es'
    assert por_seccion['Application stuck in ACCEPTED'] == 'en'


def test_carga_el_glosario(corpus):
    reindexar(corpus=corpus.carpeta)

    terminos = consultar('SELECT termino_es, termino_en FROM termino_glosario')

    assert len(terminos) == 32
    assert {'termino_es': 'respaldo', 'termino_en': 'backup'} in terminos


def test_registra_cada_ejecucion(corpus):
    reindexar(origen='subida', corpus=corpus.carpeta)

    ejecucion = consultar('SELECT * FROM ejecucion_indexacion')[0]

    assert ejecucion['origen'] == 'subida'
    assert ejecucion['estado'] == 'ok'
    assert ejecucion['documentos_leidos'] == 21
    assert ejecucion['fin'] is not None


def test_un_archivo_sin_historial_detiene_la_indexacion_y_queda_registrado(corpus):
    (corpus.carpeta / 'big-data' / 'sin-historial.md').write_text(
        '# Sin historial\n\nTexto.', encoding='utf-8'
    )

    with pytest.raises(ValueError, match='sin-historial.md no tiene historial'):
        reindexar(corpus=corpus.carpeta)

    ejecucion = consultar('SELECT estado, error FROM ejecucion_indexacion')[0]
    assert ejecucion['estado'] == 'error'
    assert 'sin-historial.md' in ejecucion['error']
    assert not consultar('SELECT id FROM documento')
