"""Usuarios de prueba y proyectos autorizados de cada uno."""


def test_lista_usuarios_de_prueba_y_proyectos_autorizados(cliente, entrar):
    usuarios = cliente.get('/api/auth/usuarios').json()
    proyectos = cliente.get('/api/proyectos', headers=entrar('maldana')).json()

    assert {u['usuario'] for u in usuarios} == {'maldana', 'hasencios', 'ebenites', 'hcampos', 'wvaldiviezo'}
    assert [p['ruta'] for p in proyectos] == ['big-data', 'glosario']
