# Alcance del piloto

Manda sobre el resto de la documentación.

## Filosofía

Minimalista pero robusto.

- Pocas piezas, cada una bien hecha, probada y fácil de explicar.
- Nada de funciones a medias: si algo no queda sólido, se recorta antes que entregarlo frágil.
- Cualquier integrante del grupo tiene que poder explicar el código en una exposición de un día completo de demo.

## Plazo y lugar

- Plazo: unas 2 semanas para todo: prototipo (E6), informe y demo final (semana 7).
- Corre en una laptop con Docker.
- El despliegue en internet es opcional y posterior, solo si sobra tiempo. No se diseña en función de eso, pero tampoco se impide: configuración por `.env`.

## Stack fijado

| Pieza | Elección |
|---|---|
| Backend | Python + FastAPI |
| Base de datos | PostgreSQL 16 + pgvector (Docker Compose): relacional y vectorial en una sola base |
| Embeddings | BGE-M3 local |
| LLM | Groq, `qwen/qwen3-32b` (gratis), cliente compatible con OpenAI |
| Frontend | Svelte 5 + Vite + Tailwind. SPA; sin SvelteKit salvo que simplifique algo; sin librerías pesadas |
| Mockups navegables | Los hace el equipo en Excalidraw, fuera del código (ver [mockups](mockups.md)) |

## Funciones incluidas

Todas obligatorias y robustas.

1. Chat RAG con citas (documento, sección, fecha, autor original, último editor) y etiqueta "generado por IA".
2. Preguntas en español o inglés; respuesta en el idioma de la pregunta; recuperación entre idiomas sin traducir.
3. Abstención cuando no hay evidencia.
4. Subir un markdown desde la interfaz → se indexa → ya se puede preguntar por él.
5. Permisos por usuario + aviso de acceso restringido (selector de usuario simulado).
6. Secretos enmascarados al indexar + hallazgo visible en el panel.
7. Valorar (1 a 5) y reportar documento desactualizado + panel del administrador simple.
8. Estado de proyecto (CU3) y ruta de lectura (CU4).
9. Respuesta en streaming (SSE): el texto aparece progresivamente; las fuentes, las citas validadas y el aviso llegan en el evento final.
10. Ciclo SECI completo: pregunta sin respuesta → aparece en "Vacíos de conocimiento" del panel → la IA genera un borrador con la plantilla → un humano lo completa y publica → se indexa → la misma pregunta ya se responde (ver [ciclo SECI](ciclo-seci.md)).
11. Base de datos integrada que registra documentos, fragmentos, consultas, respuestas, citas, valoraciones, reportes, hallazgos y auditoría.
12. Pruebas piloto por script (no en la interfaz), con métricas de calidad, tiempo y seguridad.

## Fuera de alcance

No se construye:

- OAuth real de GitLab.
- Webhooks reales.
- Reindexado nocturno.
- Panel de "cómo respondí" o traza detallada en la interfaz.
- Evaluación lanzada desde la interfaz.
- Etiquetado automático por LLM.
- Agrupación de vacíos con embeddings.
- Modo oscuro.
- Chat con historial multiturno: cada pregunta es independiente.
- Despliegue en la nube.

## Criterios de robustez

- Errores visibles para el usuario con mensajes claros: LLM caído, límite 429, base de datos sin conexión.
- Reintentos con espera ante 429.
- Validaciones de entrada: tamaño y tipo de archivo, pregunta vacía.
- Tests `pytest` de los requisitos clave.
- README que levanta todo en menos de 10 minutos.
- Un script `seed`/`reindexar` idempotente.
- Datos de demo reproducibles.
