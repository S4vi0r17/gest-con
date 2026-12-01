"""Datos del panel del administrador (RF10): indexación, hallazgos, reportes y métricas."""

ULTIMAS_EJECUCIONES = 5


def estado(con) -> dict:
    """Las últimas indexaciones y lo que hay de cada proyecto en la base."""
    ejecuciones = con.execute(
        """SELECT id, origen, inicio, fin, estado, error, duracion_ms, documentos_leidos,
               documentos_cambiados, documentos_excluidos, documentos_borrados, fragmentos_creados, hallazgos
           FROM ejecucion_indexacion ORDER BY id DESC LIMIT %s""",
        [ULTIMAS_EJECUCIONES],
    ).fetchall()
    proyectos = con.execute(
        """SELECT p.ruta, p.nombre, p.lider,
               count(*) FILTER (WHERE d.estado = 'vigente') AS vigentes,
               count(*) FILTER (WHERE d.estado <> 'vigente') AS excluidos,
               coalesce(sum(f.fragmentos), 0)::int AS fragmentos,
               max(d.indexado_en) AS indexado_en
           FROM proyecto p
           LEFT JOIN documento d ON d.proyecto_id = p.id
           LEFT JOIN (SELECT documento_id, count(*) AS fragmentos FROM fragmento GROUP BY documento_id) f
               ON f.documento_id = d.id
           GROUP BY p.id ORDER BY p.nombre"""
    ).fetchall()
    return {'ejecuciones': ejecuciones, 'proyectos': proyectos}


def hallazgos(con) -> list[dict]:
    """Secretos encontrados al indexar: dónde y a quién se avisó. El valor nunca se guardó."""
    return con.execute(
        """SELECT h.id, h.tipo, h.linea, h.estado, h.notificado_a, h.creado_en,
               p.nombre AS proyecto, d.ruta AS documento, f.seccion
           FROM hallazgo_secreto h
           JOIN documento d ON d.id = h.documento_id JOIN proyecto p ON p.id = d.proyecto_id
           LEFT JOIN fragmento f ON f.id = h.fragmento_id
           ORDER BY h.creado_en DESC, h.id"""
    ).fetchall()


def reportes(con) -> list[dict]:
    """Documentos reportados como desactualizados, los más nuevos primero."""
    return con.execute(
        """SELECT r.id, r.motivo, r.estado, r.creado_en, u.gitlab_usuario AS usuario,
               p.nombre AS proyecto, d.ruta AS documento, d.titulo, d.responsable, d.fecha_modificacion
           FROM reporte_obsoleto r
           JOIN documento d ON d.id = r.documento_id JOIN proyecto p ON p.id = d.proyecto_id
           LEFT JOIN usuario u ON u.id = r.usuario_id
           ORDER BY r.creado_en DESC, r.id DESC"""
    ).fetchall()


def metricas(con) -> dict:
    """Consultas, latencia p95, % con evidencia, valoración y citas válidas: en total y por idioma (E5)."""
    filas = con.execute(
        """SELECT c.idioma, GROUPING(c.idioma) = 1 AS total,
               count(*) AS consultas,
               percentile_cont(0.95) WITHIN GROUP (ORDER BY c.latencia_ms) AS latencia_p95_ms,
               avg(r.con_evidencia::int)::float AS con_evidencia,
               avg(v.puntaje)::float AS valoracion,
               count(v.puntaje) AS valoraciones,
               sum(coalesce(ci.validas, 0))::float
                   / nullif(sum(coalesce(ci.validas, 0) + r.citas_invalidas), 0) AS citas_validas,
               count(*) FILTER (WHERE r.id IS NULL) AS errores
           FROM consulta c
           LEFT JOIN respuesta r ON r.consulta_id = c.id
           LEFT JOIN valoracion v ON v.respuesta_id = r.id
           LEFT JOIN (SELECT respuesta_id, count(*) AS validas FROM cita GROUP BY respuesta_id) ci
               ON ci.respuesta_id = r.id
           GROUP BY GROUPING SETS ((c.idioma), ())
           ORDER BY c.idioma"""
    ).fetchall()
    # GROUPING SETS da una fila por idioma y una de total, aunque no haya consultas
    total = next(fila for fila in filas if fila['total'])
    por_idioma = [fila for fila in filas if not fila['total']]
    for fila in filas:
        del fila['total']
    del total['idioma']
    return {'total': total, 'por_idioma': por_idioma}
