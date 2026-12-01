"""Valoración de respuestas y reportes de documentos desactualizados."""


def respuesta_de(cliente, cabecera: dict) -> dict:
    return cliente.post('/api/consultas', json={'pregunta': 'puerto clientes kafka'}, headers=cabecera).json()


def test_valorar_una_respuesta_y_cambiar_el_puntaje(cliente, entrar, filas):
    cabecera = entrar('maldana')
    respuesta_id = respuesta_de(cliente, cabecera)['respuesta_id']

    cliente.post(f'/api/respuestas/{respuesta_id}/valoracion', json={'puntaje': 2}, headers=cabecera)
    cliente.post(f'/api/respuestas/{respuesta_id}/valoracion', json={'puntaje': 5}, headers=cabecera)

    assert filas('SELECT puntaje FROM valoracion') == [{'puntaje': 5}]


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


def test_reportar_un_documento_desactualizado(cliente, entrar, filas):
    cabecera = entrar('maldana')
    documento_id = respuesta_de(cliente, cabecera)['fuentes'][0]['documento_id']

    respuesta = cliente.post(
        f'/api/documentos/{documento_id}/reportes', json={'motivo': 'Puerto viejo'}, headers=cabecera
    )

    assert respuesta.status_code == 201
    assert filas('SELECT motivo, estado FROM reporte_obsoleto') == [
        {'motivo': 'Puerto viejo', 'estado': 'abierto'}
    ]


def test_no_se_reporta_un_documento_de_un_proyecto_sin_permiso(cliente, entrar, filas):
    documento_id = filas(
        "SELECT d.id FROM documento d JOIN proyecto p ON p.id = d.proyecto_id WHERE p.ruta = 'nube-privada'"
    )[0]['id']

    respuesta = cliente.post(f'/api/documentos/{documento_id}/reportes', json={}, headers=entrar('maldana'))

    assert respuesta.status_code == 404
