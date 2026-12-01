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

## Cómo quedó implementado

Código en `backend/app/vacios.py`, con el prompt en `generacion.py` y la escritura en `corpus.py`.

| Punto | Implementación |
|---|---|
| Quién | El administrador del conocimiento: el ciclo empieza en su panel |
| Vacío | Respuestas con `con_evidencia = false` en modo normal, agrupadas por texto sin mayúsculas, tildes ni signos. Su `id` es el de la consulta más reciente |
| Proyecto del documento | Lo elige el administrador al redactar |
| Encabezado | Lo arma el backend: `estado: borrador`, `tipo: guia`, `tema: [COMPLETAR: tema]` y el idioma de la pregunta |
| Cuerpo | El LLM escribe en el idioma de la pregunta, con las cinco secciones de la plantilla. Se quita un bloque ``` o un encabezado YAML que agregue por su cuenta |
| Advertencia | Si el cuerpo no trae ningún `[COMPLETAR`, la pantalla avisa que revise los datos técnicos |
| Editor | `/borradores/{id}`: la pregunta como título; arriba, el avance («12 de 18 marcadores completados»), el guardado, «Ir al siguiente marcador» y «Publicar», bloqueado hasta que no quede ninguno. Abajo, el markdown y la vista previa con el encabezado como etiquetas y los marcadores resaltados. «Ir al siguiente» selecciona el marcador y lo muestra en las dos. En pantallas anchas son dos ventanas redondas que se desplazan por dentro, sin barra; en el celular crecen con su contenido |
| Guardado | Automático, 1,5 s después de la última tecla y al salir de la pantalla o cerrar la pestaña. Sin botón «Guardar» |
| Publicar | Nombre del archivo desde el título; no pisa un documento existente. Escribe el archivo, anota el historial en `gitlab.yaml` y reindexa (`origen = publicacion`), igual que una subida |
| Después | «Hacer la pregunta de nuevo» abre Preguntar con la misma pregunta |

Publicar escribe en `corpus/`: después de ensayar la demo, ver el [guion](../guias/demo.md).

## Registro

- Cada paso se registra en la auditoría: `borrador-generado`, `borrador-editado` y `borrador-publicado`.
- Este flujo es la mejor evidencia de que el prototipo implementa el *modelo de GC* y no solo un chatbot.
