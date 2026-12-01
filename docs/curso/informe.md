# Informe del Entregable 6

Estilo, estructura y evidencias del `.docx`. Va igual que el E4.

## Estilo

- Portada con "Entregable 6" y subtítulo *Prototipo funcional (piloto) e integración*. Universidad, curso, docente, grupo e integrantes los completa el equipo al exportar: el repo no los guarda.
- Español formal.
- APA 7: "**Tabla N**" en negrita y el título en cursiva en la línea siguiente. Lo mismo con "**Figura N**".
- Las tablas y figuras se citan en el texto antes de aparecer.
- Coma decimal y "N.º".
- Referencias en APA.
- La numeración de apartados continúa la del documento consolidado.

Dónde va: un apartado 4 nuevo en el documento consolidado del E4, o un documento aparte con la misma portada. Por decidir ([preguntas abiertas](../registro/preguntas-abiertas.md)).

## Estructura sugerida

4. Prototipo funcional (piloto) e integración
   - 4.1. Alcance del piloto y adaptaciones respecto del diseño (tabla de [adaptaciones](../piloto/adaptaciones.md))
   - 4.2. Arquitectura implementada (figura de componentes y contenedores; correspondencia con TOGAF)
   - 4.3. Mockups navegables (mapa de navegación + capturas de cada pantalla)
   - 4.4. Prototipo RAG: ingesta, indexación, recuperación híbrida, generación y guardarraíles (parámetros finales frente a los iniciales)
   - 4.5. Base de datos integrada (esquema implementado, captura de las tablas con datos, índice vectorial)
   - 4.6. Integración (diagrama de secuencia real, evidencias: Swagger, registros, auditoría y prueba de extremo a extremo)
   - 4.7. Pruebas piloto: diseño, conjunto de evaluación, resultados de calidad, tiempo de respuesta y seguridad; comparación con RNF1 a RNF4, RNF7, RF6 y RF11
   - 4.8. Trazabilidad requisitos → componente → evidencia
   - 4.9. Limitaciones, lecciones aprendidas y ajustes para la semana 7 (pruebas con usuarios y demo)
   - Referencias. Agregar las nuevas: BGE-M3, Qwen3, pgvector, Groq, RRF de Cormack et al., 2009.

Apéndices: instrucciones de instalación y extracto del conjunto de evaluación.

## Evidencias

Se capturan durante el desarrollo:

- Capturas de cada pantalla (app y mockups).
- Swagger.
- Tablas de la BD con datos.
- El panel con el hallazgo de secreto.
- El aviso de acceso restringido.
- Un rechazo de inyección.
- Una abstención.
- Los gráficos de la evaluación.
- La salida de `pytest`.
