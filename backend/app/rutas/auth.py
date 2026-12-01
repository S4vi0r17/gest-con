"""Login simulado de GitLab: se elige un usuario de prueba y se recibe un token firmado."""

import hashlib
import hmac
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel

from .. import auditoria
from ..config import config
from ..db import conexion
from ..permisos import proveedor, registrar_usuario

router = APIRouter(prefix='/api', tags=['sesión'])

ROL_ADMINISTRADOR = 'administrador'


class Login(BaseModel):
    usuario: str


def _firma(usuario: str) -> str:
    return hmac.new(config().sesion_secreto.encode(), usuario.encode(), hashlib.sha256).hexdigest()


def usuario_actual(authorization: Annotated[str | None, Header()] = None) -> str:
    """Valida el token y que el usuario siga existiendo en GitLab, en cada petición."""
    # Desde el último punto: un usuario de GitLab puede tener puntos; la firma hexadecimal no
    usuario, _, firma = (authorization or '').removeprefix('Bearer ').rpartition('.')
    if not usuario or not hmac.compare_digest(firma, _firma(usuario)) or not proveedor.usuario(usuario):
        raise HTTPException(401, 'Sesión no válida. Vuelve a iniciar sesión.')
    return usuario


Usuario = Annotated[str, Depends(usuario_actual)]


def administrador_actual(usuario: Usuario) -> str:
    """El panel y el ciclo SECI son del administrador del conocimiento (roles del diseño)."""
    if proveedor.usuario(usuario)['rol'] != ROL_ADMINISTRADOR:
        raise HTTPException(403, 'Esta sección es solo para el administrador del conocimiento.')
    return usuario


Administrador = Annotated[str, Depends(administrador_actual)]


def _publico(usuario: str, datos: dict) -> dict:
    return {
        'usuario': usuario,
        'nombre': datos['nombre'],
        'rol': datos['rol'],
        'idioma': datos.get('idioma', 'es'),
    }


def perfil(usuario: str) -> dict:
    return _publico(usuario, proveedor.usuario(usuario)) | {
        'proyectos': proveedor.proyectos_autorizados(usuario)
    }


@router.get('/auth/usuarios')
def usuarios_de_prueba() -> list[dict]:
    """Los usuarios del GitLab simulado, para elegir con cuál entrar. En producción no existe: hay OAuth."""
    return [_publico(usuario, datos) for usuario, datos in proveedor.usuarios().items()]


@router.post('/auth/login')
def login(datos: Login) -> dict:
    """Simula «Iniciar sesión con GitLab». El token no se guarda en ninguna base."""
    if not proveedor.usuario(datos.usuario):
        raise HTTPException(401, 'Ese usuario no existe en GitLab.')
    with conexion() as con:
        usuario_id = registrar_usuario(con, datos.usuario)
        auditoria.registrar(con, 'login', usuario_id)
    return {'token': f'{datos.usuario}.{_firma(datos.usuario)}', 'usuario': perfil(datos.usuario)}


@router.get('/me')
def me(usuario: Usuario) -> dict:
    """El usuario de la sesión y los proyectos que puede leer hoy."""
    return perfil(usuario)
