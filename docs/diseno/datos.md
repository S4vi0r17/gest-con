# Datos

Diseño de los entregables 1 a 5. No se contradice: un cambio en el piloto va a [adaptaciones](../piloto/adaptaciones.md).

## Principios

- GitLab es la fuente de verdad del contenido y de los permisos.
- Los tokens de usuario no se guardan en ninguna base.

## Entidades

| Entidad | Atributos |
|---|---|
| Proyecto | id GitLab, ruta, líder |
| Documento | ruta, idioma predominante, fechas de creación y modificación, autor original, último editor, commit, estado |
| Fragmento | sección, idioma, hash, estado de secreto |
| Etiqueta | nombre, tipo (tipo de documento o tema) |
| Término de glosario | ES, EN, definición |
| Usuario | id y nombre de GitLab, idioma preferido |
| Consulta | usuario, fecha y hora, idioma, latencia |
| Respuesta | hubo evidencia, se mostró aviso |
| Cita | respuesta ↔ fragmento |
| Valoración | 1 a 5 |
| Reporte de obsoleto | documento, usuario, estado |
| Hallazgo de secreto | fragmento, tipo, notificado |
| Evento de auditoría | consulta, acción, fecha y hora |

## Campos del índice vectorial

| Campo | Nota |
|---|---|
| `fragmento_id` | — |
| `proyecto_id` | Filtro de permisos |
| `ruta`, `rama`, `commit`, `seccion` | — |
| `texto` | Búsqueda léxica |
| `idioma` | — |
| `embedding` | 1024 dimensiones |
| `fecha_creacion`, `fecha_modificacion` | — |
| `autor_original`, `ultimo_editor` | — |
| `etiquetas` | — |
| `estado` | Solo se recupera *vigente* |
| `estado_secreto` | Limpio o enmascarado |
| `hash_contenido` | — |

## Encabezado del documento

Propuesto al inicio de cada markdown. Los documentos antiguos no lo tienen: se tratan como *vigente* y el LLM sugiere etiquetas.

```yaml
tipo: guia            # guia | estado-proyecto | referencia | glosario | otro
tema: big-data        # vocabulario controlado
idioma: es
responsable: usuario_gitlab
estado: vigente       # vigente | archivado | reemplazado
proxima_revision: 2027-02-15
reemplazado_por:
```

## Estados del documento

| Estado | Cuándo | Uso |
|---|---|---|
| Borrador | Rama de trabajo | No se indexa |
| Vigente | Rama principal | Se usa |
| En revisión | Reporte abierto o revisión vencida; se deduce de la BD | Se usa con aviso |
| Archivado | | No se usa; el historial queda en Git |

## Taxonomía

- Tipo de documento: guía, estado de proyecto, referencia técnica, glosario, otro.
- Tema: de un vocabulario controlado.
- El glosario bilingüe amplía la consulta con equivalentes en el otro idioma y fija la terminología del LLM.
