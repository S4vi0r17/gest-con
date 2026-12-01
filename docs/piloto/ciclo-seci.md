# Ciclo SECI

La función que muestra el modelo de gestión del conocimiento, no solo un chatbot.

Muestra en vivo el ciclo del modelo del E4 (apartado 2.1.4): *una pregunta que el asistente no puede responder revela un vacío; un ingeniero lo externaliza con una plantilla; el documento se combina con el resto mediante el índice; otras personas lo internalizan al consultarlo.*

## Pasos

1. Identificación: toda respuesta con `con_evidencia = false` se lista en el panel, en "Vacíos de conocimiento": pregunta, idioma, cuántas veces se preguntó y fecha. Se agrupa por texto normalizado; nada de clustering.
2. Captura (externalización asistida): botón "Redactar borrador" → el LLM genera un markdown con:
   - el encabezado YAML: `estado: borrador`, `tipo`, `tema` e `idioma` según la política de idioma;
   - la plantilla del E4: Propósito, Prerrequisitos, Pasos, Errores frecuentes, Contacto.
3. Validación (humano en el circuito): el borrador se abre en un editor simple (campo de texto con vista previa del markdown) donde el "ingeniero" completa los marcadores. No se puede publicar mientras queden `[COMPLETAR`.
4. Difusión: "Publicar" → `estado: vigente` → se guarda en `corpus/<proyecto>/` → se indexa (misma ruta que subir un markdown) → el vacío se marca como "resuelto" con enlace al documento.
5. Internalización: se vuelve a hacer la misma pregunta y ahora responde con cita al nuevo documento, incluso si se pregunta en el otro idioma.

## Regla crítica del borrador

- Como no hay evidencia, el LLM **no inventa datos técnicos**.
- Estructura la pregunta y deja marcadores `[COMPLETAR: …]` donde va el conocimiento del ingeniero.
- Lo indica el prompt y se valida: si el borrador no tiene marcadores, se muestra una advertencia.

## Registro

- Cada paso se registra en la auditoría.
- Este flujo es la mejor evidencia de que el prototipo implementa el *modelo de GC* y no solo un chatbot.
