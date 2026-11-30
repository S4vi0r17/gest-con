# Contexto del proyecto

El proyecto en una página. Diseño de los entregables 1 a 5. No se contradice: un cambio en el piloto va a [adaptaciones](../piloto/adaptaciones.md).

## Organización

- Huawei, área de IT Delivery en Lima.
- Desarrolla y despliega proyectos de TI para operadoras de telecomunicaciones: telecom, almacenamiento, big data y nube privada.
- Lleva varios proyectos a la vez, los equipos rotan y participa la casa matriz, que trabaja en inglés.
- El problema se observó en el proyecto Big Data, que es el piloto.

## Punto de dolor

- La documentación técnica está repartida en muchos repositorios de un GitLab autoalojado, en archivos markdown independientes.
- No hay un punto único de consulta y se mezclan español e inglés.
- Para encontrar algo hay que recorrer repositorios o preguntar a un ingeniero.

## Impacto

- La casa matriz se queda rezagada si no lee español.
- Los practicantes pierden su primer mes en lecturas poco orientadas.
- Los ingenieros son interrumpidos por consultas.
- Los gestores no obtienen respuestas rápidas.

## Causas raíz

- No hay índice común.
- No hay política de idioma.
- El conocimiento tácito no se captura.
- Nadie es responsable de actualizar la documentación.

## Insight (SECI)

El área socializa mucho, pero externaliza y combina poco su conocimiento.

## Solución

Un asistente RAG sobre la documentación de GitLab.

- El usuario inicia sesión con su cuenta de GitLab, pregunta en español o inglés y recibe la respuesta en su idioma.
- La respuesta se redacta **solo con fragmentos de documentos que ya está autorizado a leer**.
- Cita documento, sección, fecha de modificación, autor original y último editor.
- Si hay información relevante en un proyecto al que no tiene acceso, el asistente avisa sin mostrar el contenido.
- Complementos no técnicos: índice maestro de repositorios, glosario bilingüe y política de idioma.

## Modelo conceptual

Cuatro etapas:

1. Captura: lee markdown, divide por sección, detecta idioma.
2. Organización: etiqueta y guarda cada fragmento como vector.
3. Distribución: chat con citas y filtro de permisos.
4. Aplicación: valoraciones y reportes que mejoran el contenido.

## Marcos adoptados

- SECI (procesos) dentro de ISO 30401 (sistema de gestión).
- TOGAF acotado: dominios de negocio, datos, aplicaciones y tecnología; fases B a D del ADM.
- ISO/IEC 27001.
- Ley N.º 29733 (datos personales) y su Reglamento D. S. 016-2024-JUS.
- Ley N.º 31814 (IA) y su Reglamento D. S. 115-2025-PCM.
- ISO/IEC 42001 como referencia.
- Scrum/Kanban con sprints semanales.
- Modelo de capital intelectual de Bontis.
- Comunidad de práctica según Wenger.
