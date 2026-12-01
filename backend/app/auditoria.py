"""Auditoría: una fila por acción del usuario (login, consulta, valoración, reporte, subida...)."""

from psycopg.types.json import Jsonb


def registrar(con, accion: str, usuario_id: int, consulta_id: int | None = None, detalle: dict | None = None):
    con.execute(
        """INSERT INTO evento_auditoria (usuario_id, consulta_id, accion, detalle)
           VALUES (%s, %s, %s, %s)""",
        [usuario_id, consulta_id, accion, Jsonb(detalle) if detalle else None],
    )
