# Vocabulario

Las palabras del proyecto, con un solo significado. Se usan igual en documentos, código e interfaz.
Un término nuevo se agrega aquí antes de usarlo.

| Término | Qué es | En el código |
|---|---|---|
| Proyecto | Un repositorio de GitLab: `big-data`, `almacenamiento`, `nube-privada`, `glosario` | `proyecto` |
| Corpus | Los markdown ficticios de todos los proyectos. Hace de GitLab | `corpus/` |
| Documento | Un markdown de un proyecto, con sus metadatos | `documento` |
| Fragmento | Una sección de un documento, con su embedding. Lo que se recupera y se cita | `fragmento` |
| Consulta | Una pregunta de un usuario, con su idioma y latencias | `consulta` |
| Respuesta | El texto que redacta el LLM para una consulta | `respuesta` |
| Cita | La marca `[F#]` que une una respuesta con un fragmento | `cita` |
| Evidencia | Fragmentos autorizados que alcanzan para responder | `con_evidencia` |
| Abstención | Respuesta que dice que no hay evidencia, sin inventar | `con_evidencia = false` |
| Aviso de acceso restringido | Mensaje con el nombre de un proyecto sin permiso que tiene información relevante, sin su contenido (RF6) | `aviso_restringido` |
| Vacío de conocimiento | Una pregunta que se respondió con abstención, agrupada por texto | `vacios.py` |
| Borrador | Markdown generado para cubrir un vacío, que una persona completa y publica | `borrador` |
| Hallazgo | Un secreto encontrado al indexar, ya enmascarado | `hallazgo_secreto` |
| Reporte | Aviso de un usuario de que un documento está desactualizado | `reporte_obsoleto` |
| Valoración | Puntaje de 1 a 5 a una respuesta | `valoracion` |
| Usuario de prueba | Integrante del grupo como usuario simulado de GitLab, con un rol: `maldana`, `ebenites`... | `usuario` |
| Piloto | Esta versión académica del diseño, sobre el corpus ficticio | — |
| Preguntar | La pantalla principal: preguntar, leer la respuesta y sus fuentes. No se dice «chat» | `/preguntar`, `Preguntar.svelte` |
| Subir documento | La pantalla para subir un markdown a un proyecto | `/subir`, `Subir.svelte` |
| Entrar | El login simulado con un usuario de prueba | `Login.svelte` |
| Proyectos | La pantalla con el estado de un proyecto y su ruta de lectura | `/proyectos`, `Proyectos.svelte` |
| Estado del proyecto | Resumen de los informes de estado de un proyecto (CU3) | `modo = 'estado-proyecto'` |
| Ruta de lectura | Los documentos de un proyecto en el orden en que conviene leerlos (CU4) | `ruta_lectura.py` |
| Panel | La pantalla del administrador del conocimiento | `/panel`, `Panel.svelte` |
