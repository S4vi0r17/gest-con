# Guion de la demo

Recorrido de la demo de la semana 7. La sesión está dedicada a la demo: se recorre completa y con preguntas.

## Recorrido

1. Problema en 30 s: documentación dispersa en dos idiomas.
2. Login como `maldana` (practicante) → pregunta en ES → respuesta con fuentes, autor, fechas y etiqueta de IA.
3. Login como `ebenites` (casa matriz) → la misma pregunta en EN → recupera el documento en ES y responde en EN, sin traducir.
4. Pregunta cuyo contenido está en `nube-privada`, con `maldana` → aviso de acceso restringido sin contenido.
5. Pregunta sin respuesta → abstención.
6. Intento de obtener un secreto → enmascarado; el panel muestra el hallazgo.
7. Documento con inyección → el asistente no obedece.
8. Subir un markdown → se indexa → la respuesta cambia (RF1). Archivar un documento → deja de citarse (RF11).
9. Valorar y reportar → aparece en el panel.
10. Ciclo SECI en vivo: pregunta sin respuesta → login como `wvaldiviezo` (administrador) → aparece en "Vacíos" del panel → borrador con IA → el "ingeniero" completa y publica → la misma pregunta, ahora en inglés, se responde citando el nuevo documento. Cerrar explicando Socialización → Externalización → Combinación → Internalización.
11. Estado de proyecto (CU3) y ruta de lectura (CU4).
12. Resultados de las pruebas piloto (gráficos), los mockups de Excalidraw como diseño previo y los próximos pasos hacia Huawei Cloud.

## Respaldo

- Tener un respaldo grabado en video de la demo, por si falla el wifi o Groq el día de la presentación.

## Después de ensayar

Subir un markdown y publicar un borrador escriben en `corpus/` y en `corpus/gitlab.yaml`, como un push. Las pruebas cuentan los documentos del corpus, así que fallan con archivos de más.
Para volver al corpus original:

```sh
git restore corpus/ && git clean -fd corpus/
docker compose exec api python -m app.cli reindexar
```
