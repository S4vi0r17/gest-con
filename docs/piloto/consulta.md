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

## Modos especiales

- CU3: modo "estado del proyecto". Filtro `tipo = estado-proyecto`, orden por fecha.
- CU4: `GET /api/proyectos/{id}/ruta-lectura`.

## Streaming

- `POST /api/consultas/stream` (Server-Sent Events).
- Se conserva `POST /api/consultas` sin streaming para los tests y la evaluación.

Orden de eventos:

| Evento | Qué lleva |
|---|---|
| `meta` | Id de consulta e idioma detectado |
| `aviso` | Proyectos restringidos, si los hay |
| `token` | Texto incremental |
| `final` | Respuesta completa validada, fuentes, citas válidas, `con_evidencia`, latencias e id de respuesta para valorar |

Compatibilidad con el guardarraíl:

- Los secretos ya se enmascaran al indexar: el LLM nunca los recibe.
- Aun así, se aplica un filtro de secretos por ventana sobre el flujo antes de emitir cada trozo.
- La validación de citas se hace sobre el texto completo en el evento `final`.
- Si hay citas inválidas, la interfaz reemplaza el texto por la versión validada del evento `final`.

Otras reglas:

- Sin evidencia, no se llama al LLM con fragmentos irrelevantes: se emite directamente la abstención.
- La latencia se mide como tiempo al primer token y tiempo total. Ambos se reportan en la evaluación; RNF4 usa el total.
