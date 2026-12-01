"""La API arranca y el esquema tiene sus tablas."""

from fastapi.testclient import TestClient

from app.main import app


def test_la_api_llega_a_postgres_y_pgvector():
    respuesta = TestClient(app).get('/api/salud')

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos['estado'] == 'ok'
    assert datos['pgvector'] is not None
    assert datos['tablas'] == 14
