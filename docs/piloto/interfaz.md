# Interfaz

Pantallas del frontend, conectadas a la API. Los wireframes de origen están en [interfaz del diseño](../diseno/interfaz.md).

## Pantallas

| Pantalla | Qué tiene |
|---|---|
| Login | "Iniciar sesión con GitLab" → selector de usuario de prueba, con nota de simulación |
| Chat | Filtros (proyecto, tema, idioma); respuesta con marcas [F#] clicables; tarjetas de fuente (documento, sección, fecha, autor original, último editor, antigüedad); aviso de acceso restringido; etiqueta de IA; estrellas 1 a 5; botón "Reportar desactualizado" |
| Detalle del documento o fuente | Metadatos, texto del fragmento y enlace "ver en GitLab" simulado |
| Ruta de lectura y estado del proyecto | Ruta de lectura de un proyecto (CU4) y estado del proyecto (CU3) |
| Subir markdown | Para la demo de RF1 |
| Panel del administrador | Estado de indexación, hallazgos de secretos, reportes, vacíos de conocimiento (con el botón "Redactar borrador") y métricas: consultas, latencia p95, % con evidencia, valoración promedio, por idioma |
| Editor de borrador | [Ciclo SECI](ciclo-seci.md): textarea, vista previa del markdown y "Publicar" |

## Diseño

- Limpio, sobrio y consistente: una paleta, una tipografía, espaciado generoso.
- Estados de carga, vacío y error en cada pantalla.
- Que se vea "producto", no "tarea".
