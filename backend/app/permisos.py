"""Permisos: qué proyectos puede leer cada usuario. Se consultan en cada pregunta, sin caché (RF4, D7)."""

from typing import Protocol

from . import gitlab_simulado


class SinPermiso(Exception):
    """El usuario pidió un proyecto que no puede leer. La API responde 403 (main.py)."""


class ProveedorPermisos(Protocol):
    """Lo que el asistente necesita de GitLab. Hoy lo cumple el simulado; en producción, GitLab (R5)."""

    def usuarios(self) -> dict[str, dict]: ...

    def usuario(self, nombre: str) -> dict | None: ...

    def proyectos_autorizados(self, nombre: str) -> list[str]: ...


class GitLabSimulado:
    def usuarios(self) -> dict[str, dict]:
        return gitlab_simulado.leer()['usuarios']

    def usuario(self, nombre: str) -> dict | None:
        return self.usuarios().get(nombre)

    def proyectos_autorizados(self, nombre: str) -> list[str]:
        usuario = self.usuario(nombre)
        return list(usuario['proyectos']) if usuario else []


proveedor: ProveedorPermisos = GitLabSimulado()


def registrar_usuario(con, nombre: str) -> int:
    """Guarda en la base el usuario de GitLab: solo su identificador y perfil, nunca un token."""
    datos = proveedor.usuario(nombre) or {}
    return con.execute(
        """INSERT INTO usuario (gitlab_usuario, nombre, rol, idioma_preferido) VALUES (%s, %s, %s, %s)
           ON CONFLICT (gitlab_usuario) DO UPDATE SET nombre = EXCLUDED.nombre, rol = EXCLUDED.rol,
               idioma_preferido = EXCLUDED.idioma_preferido
           RETURNING id""",
        [nombre, datos.get('nombre'), datos.get('rol'), datos.get('idioma', 'es')],
    ).fetchone()['id']
