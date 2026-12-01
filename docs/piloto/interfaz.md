# Interfaz

Pantallas del frontend, conectadas a la API. Los wireframes de origen están en [interfaz del diseño](../diseno/interfaz.md).

## Pantallas

| Pantalla | Qué tiene |
|---|---|
| Entrar | "Iniciar sesión con GitLab" → selector de usuario de prueba, con nota de simulación |
| Preguntar | Filtros (proyecto, tipo de documento e idioma, como en el wireframe del E4); respuesta en streaming con marcas [F#] clicables; tarjetas de fuente (documento, sección, fecha, autor original, último editor, antigüedad); aviso de acceso restringido; etiqueta de IA; estrellas 1 a 5; botón "Reportar desactualizado" |
| Detalle de la fuente | Dentro de la tarjeta de cada fuente: «Ver fragmento» despliega el texto citado y «Abrir en GitLab» lleva al enlace simulado |
| Ruta de lectura y estado del proyecto | Ruta de lectura de un proyecto (CU4) y estado del proyecto (CU3) |
| Subir markdown | Para la demo de RF1 |
| Panel del administrador | Estado de indexación, hallazgos de secretos, reportes, vacíos de conocimiento (con el botón "Redactar borrador") y métricas: consultas, latencia p95, % con evidencia, valoración promedio, por idioma |
| Editor de borrador | [Ciclo SECI](ciclo-seci.md): campo de texto, vista previa del markdown y "Publicar" |

## Diseño

Tokens, letra y reglas en [diseño](../convenciones/diseno.md).

- Un sistema, Grafito y rosa: tokens semánticos, tres familias de letra con un trabajo cada una y movimiento con resorte.
- Estados de carga, vacío y error en cada pantalla.
- Que se vea "producto", no "tarea".
- Valoración con estrellas de 1 a 5 (RF5), no «Útil / No útil» como en el wireframe.
