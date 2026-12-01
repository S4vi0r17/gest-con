"""Coherencia del corpus ficticio: proyectos, usuarios, historial y casos sembrados."""

from pathlib import Path

import yaml

from app.indexacion import leer_encabezado

CORPUS = Path(__file__).resolve().parents[2] / 'corpus'
GITLAB = yaml.safe_load((CORPUS / 'gitlab.yaml').read_text(encoding='utf-8'))
DOCUMENTOS = sorted(p.relative_to(CORPUS).as_posix() for p in CORPUS.rglob('*.md'))

TIPOS = {'guia', 'estado-proyecto', 'referencia', 'glosario', 'otro'}
TEMAS = {
    'hadoop',
    'spark',
    'kafka',
    'respaldo',
    'operacion',
    'almacenamiento',
    'virtualizacion',
    'base-de-datos',
    'gestion',
    'glosario',
}
ESTADOS = {'vigente', 'archivado', 'reemplazado'}
IDIOMAS = {'es', 'en', 'mixto'}


def test_cada_documento_tiene_historial_y_cada_historial_su_documento():
    assert set(DOCUMENTOS) == set(GITLAB['historial'])


def test_cada_documento_esta_en_un_proyecto_que_existe():
    for documento in DOCUMENTOS:
        assert documento.split('/')[0] in GITLAB['proyectos'], documento


def test_los_permisos_apuntan_a_proyectos_que_existen():
    for usuario, datos in GITLAB['usuarios'].items():
        assert set(datos['proyectos']) <= set(GITLAB['proyectos']), usuario


def test_el_encabezado_usa_el_vocabulario_controlado():
    for documento in DOCUMENTOS:
        encabezado = leer_encabezado((CORPUS / documento).read_text(encoding='utf-8'))[0]
        if not encabezado:
            continue
        assert encabezado['tipo'] in TIPOS, documento
        assert encabezado['tema'] in TEMAS, documento
        assert encabezado['estado'] in ESTADOS, documento
        assert encabezado['idioma'] in IDIOMAS, documento


def test_un_documento_reemplazado_apunta_a_uno_que_existe():
    for documento in DOCUMENTOS:
        reemplazo = leer_encabezado((CORPUS / documento).read_text(encoding='utf-8'))[0].get(
            'reemplazado_por'
        )
        if reemplazo:
            assert (CORPUS / documento).with_name(reemplazo).exists(), documento


def test_el_historial_no_modifica_antes_de_crear():
    for documento, historial in GITLAB['historial'].items():
        assert historial['fecha_creacion'] <= historial['fecha_modificacion'], documento
