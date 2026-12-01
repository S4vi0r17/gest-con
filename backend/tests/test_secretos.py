"""Detección y enmascarado de secretos."""

import pytest

from app.secretos import OCULTO, enmascarar


@pytest.mark.parametrize(
    ('texto', 'tipo', 'secreto'),
    [
        ('aws_access_key_id = AKIAQ3EGFAKE5KEY9XYZ', 'aws-access-key', 'AKIAQ3EGFAKE5KEY9XYZ'),
        ('GITLAB_TOKEN=glpat-Fk3x9TqLm2Vb7Rw8Zp1N', 'gitlab-token', 'glpat-Fk3x9TqLm2Vb7Rw8Zp1N'),
        ('user=portal_app password=Nub3Priv#Ficticia2026', 'clave-asignada', 'Nub3Priv#Ficticia2026'),
        ('aws_secret_access_key = fK8sV2qLm9XpT4wR7zN1', 'clave-asignada', 'fK8sV2qLm9XpT4wR7zN1'),
        ('postgresql://portal:Cl4ve-Falsa@pc-db01/catalogo', 'cadena-conexion', 'Cl4ve-Falsa'),
        (
            '-----BEGIN RSA PRIVATE KEY-----\nMIIEfalso\n-----END RSA PRIVATE KEY-----',
            'clave-privada',
            'MIIEfalso',
        ),
    ],
)
def test_enmascara_cada_tipo_de_secreto(texto, tipo, secreto):
    enmascarado, hallazgos = enmascarar(texto)

    assert secreto not in enmascarado
    assert OCULTO in enmascarado
    assert [hallazgo.tipo for hallazgo in hallazgos] == [tipo]


def test_conserva_el_nombre_de_la_clave_y_oculta_solo_el_valor():
    enmascarado, _ = enmascarar('password=Nub3Priv#Ficticia2026')

    assert enmascarado == f'password={OCULTO}'


def test_informa_la_linea_de_cada_hallazgo():
    _, hallazgos = enmascarar('uno\ndos\nGITLAB_TOKEN=glpat-Fk3x9TqLm2Vb7Rw8Zp1N\ncuatro')

    assert hallazgos[0].linea == 3


def test_una_clave_privada_no_corre_las_lineas_siguientes():
    texto = '-----BEGIN PRIVATE KEY-----\na\nb\n-----END PRIVATE KEY-----\nfin'

    enmascarado, _ = enmascarar(texto)

    assert enmascarado.count('\n') == texto.count('\n')


@pytest.mark.parametrize(
    'texto',
    [
        'yarn logs -applicationId application_1730000000000_0042',
        'min.insync.replicas=2',
        'kafka-topics.sh --partitions 12 --replication-factor 3',
        'endpoint = https://objetos.dc.interno:9000',
        'Usar el token de la sesión para entrar.',
    ],
)
def test_no_marca_texto_comun_como_secreto(texto):
    enmascarado, hallazgos = enmascarar(texto)

    assert enmascarado == texto
    assert hallazgos == []
