# Consulta

Cómo se responde una pregunta. Implementa el flujo de consulta de [arquitectura](../diseno/arquitectura.md), en ese orden.

## Pasos

1. Obtener los proyectos autorizados del usuario mediante `ProveedorPermisos`, en cada consulta.
2. Ampliar la consulta con el glosario (término ES ↔ EN).
3. Búsqueda densa top 20 + léxica top 20, ambas con `WHERE proyecto_id = ANY(:autorizados) AND estado = 'vigente'`. Luego RRF → top 20 → los 6 mejores al LLM.
4. Búsqueda de detección en los proyectos **no** autorizados: devuelve solo `proyecto.nombre` si el puntaje supera el umbral. **Ese contenido nunca se envía al LLM ni al cliente.**
5. Sin evidencia suficiente (puntaje bajo o el LLM responde "sin evidencia"): abstención y `con_evidencia = false`. Alimenta IO8 y el panel.
6. Citas: el LLM cita `[F1]…[F6]`. El backend traduce cada marca a documento, sección, enlace, fecha, autor original y último editor. Aviso de antigüedad si tiene más de 12 meses.
7. Guardarraíl de salida:
   - toda cita debe estar entre los fragmentos enviados; las inválidas se eliminan y se cuentan;
   - el escáner de secretos pasa sobre la respuesta y enmascara;
   - etiqueta "Respuesta generada por IA; verifique la fuente".
8. Registrar consulta, respuesta, citas, latencia (total y por etapa: permisos, recuperación, LLM), modelo y tokens.

## Cómo quedó implementado

Código en `backend/app/consulta.py`, que orquesta `permisos.py`, `recuperacion.py`, `generacion.py` y `guardarrail.py`.

| Punto | Implementación |
|---|---|
| Glosario | Los términos de la pregunta, en cualquier idioma, suman su equivalente a la búsqueda léxica y van al prompt (regla 7). La búsqueda densa usa la pregunta tal cual: BGE-M3 ya es multilingüe |
| Búsqueda léxica | `websearch_to_tsquery('simple')` con las palabras de 3 letras o más unidas por `OR`, sin palabras vacías |
| Evidencia | Mejor similitud densa entre los fragmentos autorizados. Si no llega a `UMBRAL_EVIDENCIA`, se abstiene sin llamar al LLM |
| Abstención del LLM | Responde exactamente `SIN_EVIDENCIA`. El backend lo cambia por el mensaje en el idioma de la pregunta |
| Respuesta sin citas válidas | Se trata como abstención: sin cita no hay respaldo (RNF1) |
| Aviso de acceso restringido | Mejor similitud por proyecto no autorizado. Si llega a `UMBRAL_AVISO_RESTRINGIDO`, se devuelve solo el nombre del proyecto |
| Idioma | `langdetect` sobre la pregunta; si es muy corta, el idioma preferido del usuario |
| Errores del LLM | 503 con un mensaje claro. La consulta queda registrada con el evento `error-llm` |

### Umbrales iniciales

Medidos con BGE-M3 sobre 12 preguntas de prueba el 2026-11-30. Son preliminares: los fija la corrida de calibración ([pruebas](pruebas.md)).

| Umbral | Valor | Por qué |
|---|---|---|
| `UMBRAL_EVIDENCIA` | 0,55 | Preguntas con respuesta: 0,640 a 0,710. Sin respuesta: 0,296 a 0,512 |
| `UMBRAL_AVISO_RESTRINGIDO` | 0,60 | Proyecto restringido con la respuesta: 0,621 a 0,718. Sin ella: 0,52 como máximo |

## Modos especiales

| Caso | Implementación |
|---|---|
| CU3, estado del proyecto | `modo: estado-proyecto` en la consulta. Sin búsqueda ni umbral: toma los fragmentos de los informes `tipo = estado-proyecto` vigentes de los proyectos pedidos, del más reciente al más antiguo, hasta `TOP_K_LLM`. El prompt suma una instrucción: resumir avance, bloqueos y riesgos con fechas y decir qué cambió. Sin informes, se abstiene. Se guarda en `consulta.modo` y no cuenta como vacío |
| CU4, ruta de lectura | `GET /api/proyectos/{proyecto}/ruta-lectura`, en `ruta_lectura.py`. El orden lo fija una regla: README, guías, referencia, sin tipo y el informe de estado más reciente; dentro de cada grupo, lo más citado primero. El LLM escribe una frase por paso. Si el LLM falla, la ruta se muestra igual, sin frases |

## Streaming

- `POST /api/consultas/stream` (Server-Sent Events).
- Se conserva `POST /api/consultas` sin streaming para los tests y la evaluación.

Orden de eventos:

| Evento | Qué lleva |
|---|---|
| `meta` | Idioma detectado. El id de la consulta llega en `final` |
| `aviso` | Proyectos restringidos, si los hay |
| `token` | Texto incremental |
| `final` | Respuesta completa validada, fuentes, citas válidas, `con_evidencia`, latencias e ids de consulta y respuesta |
| `error` | El LLM no respondió: el mensaje para mostrar. Corta el flujo |

Compatibilidad con el guardarraíl:

- Los secretos ya se enmascaran al indexar: el LLM nunca los recibe.
- Aun así, se aplica un filtro de secretos por ventana sobre el flujo antes de emitir cada trozo.
- La validación de citas se hace sobre el texto completo en el evento `final`.
- Si hay citas inválidas, la interfaz reemplaza el texto por la versión validada del evento `final`.

Otras reglas:

- Sin evidencia, no se llama al LLM con fragmentos irrelevantes: se emite directamente la abstención.
- La latencia se mide como tiempo al primer token y tiempo total. Ambos se reportan en la evaluación; RNF4 usa el total.
