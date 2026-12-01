# Interfaz

Pantallas del frontend, conectadas a la API. Los wireframes de origen están en [interfaz del diseño](../diseno/interfaz.md).

## Pantallas

| Pantalla | Qué tiene |
|---|---|
| Entrar | "Iniciar sesión con GitLab" → selector de usuario de prueba, con nota de simulación |
| Preguntar | Filtros (proyecto, tipo de documento e idioma, como en el wireframe del E4); respuesta en streaming con marcas [F#] clicables; tarjetas de fuente (documento, sección, fecha, autor original, último editor, antigüedad); aviso de acceso restringido; etiqueta de IA; estrellas 1 a 5; botón "Reportar desactualizado" |
| Detalle de la fuente | Dentro de la tarjeta de cada fuente: «Ver fragmento» despliega el texto citado y «Abrir en GitLab» lleva al enlace simulado |
| Proyectos (`/proyectos`) | Selector de proyecto; estado del proyecto en streaming con sus fuentes (CU3) y ruta de lectura con el porqué de cada paso (CU4) |
| Subir markdown | Para la demo de RF1 |
| Panel del administrador (`/panel`) | Solo el rol `administrador` ve el enlace. Métricas (consultas, latencia p95, % con evidencia, valoración promedio y citas válidas, en total y por idioma), vacíos de conocimiento con "Redactar borrador", indexación con "Reindexar", hallazgos de secretos y reportes |
| Editor de borrador (`/borradores/{id}`) | [Ciclo SECI](ciclo-seci.md): campo de texto, encabezado y vista previa con los marcadores resaltados, "ir al siguiente" marcador, guardado automático y "Publicar". Un borrador ya publicado muestra su documento y "Hacer la pregunta de nuevo" |

## Diseño

Tokens, letra y reglas en [diseño](../convenciones/diseno.md).

- Un sistema, Grafito y rosa: tokens semánticos, tres familias de letra con un trabajo cada una y movimiento con resorte.
- Estados de carga, vacío y error en cada pantalla.
- Que se vea "producto", no "tarea".
- Valoración con estrellas de 1 a 5 (RF5), no «Útil / No útil» como en el wireframe.
