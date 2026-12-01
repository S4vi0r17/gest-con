# Indexación

Cómo el corpus entra a la base. Código en `backend/app/indexacion.py`; se corre con `python -m app.cli reindexar`.

## Pasos por documento

1. Se recorre `corpus/<proyecto>/**.md` de cada proyecto de `gitlab.yaml`.
2. Huella: SHA-256 del archivo más su historial. Si no cambió, se salta.
3. Se enmascaran los secretos de todo el archivo ([secretos](#secretos)). Desde aquí, el secreto ya no existe para la base, el embedding ni el LLM.
4. Se separa el encabezado YAML. Sin encabezado, el documento es vigente.
5. Autor original, último editor y fechas salen del `historial` de `gitlab.yaml`. Un archivo sin historial detiene la indexación con un mensaje claro.
6. Documentos `archivado` o `reemplazado`: se guardan con su estado y sin fragmentos (RF11).
7. Se corta en fragmentos, se detecta el idioma de cada uno y se vectorizan con BGE-M3.
8. Se reemplazan los fragmentos y hallazgos anteriores del documento.

Al final, los documentos que ya no están en el corpus se borran con sus fragmentos, y se recarga el glosario.
Todo corre en una transacción: si algo falla, la base queda como estaba.

## Corte

| Regla | Valor |
|---|---|
| Unidad | Una sección por encabezado (`#` a `######`). Un `#` dentro de un bloque de código no corta |
| Sección del fragmento | Ruta de títulos: `Configuración de Kafka > Puertos` |
| Tamaño máximo | 2000 caracteres (≈ 500 tokens). Una sección más larga se divide por párrafos, sin partir tablas ni bloques de código |
| Solape | Las últimas 40 palabras (≈ 50 tokens) del trozo anterior, solo en secciones largas |
| Texto del embedding | `Proyecto / ruta`, la sección y el texto |

## Idioma

- Por fragmento, con `langdetect`, entre español e inglés. El código no cuenta.
- Un fragmento con muy poca prosa toma el idioma del documento.
- Idioma del documento: el del encabezado; si no tiene, `mixto` cuando cada idioma pasa del 20 % de los fragmentos.

## Secretos

Código en `backend/app/secretos.py`. Se oculta el valor y queda el nombre de la clave: `password=[SECRETO OCULTO]`.

| Tipo | Detecta |
|---|---|
| `clave-privada` | Bloques PEM `BEGIN ... PRIVATE KEY` |
| `aws-access-key` | `AKIA` o `ASIA` y 16 caracteres |
| `gitlab-token` | `glpat-` y 20 caracteres o más |
| `cadena-conexion` | La contraseña de `esquema://usuario:contraseña@host` |
| `clave-asignada` | `password`, `secret`, `token`, `api_key` o `contraseña` seguidos de `=` o `:` y un valor de 6 caracteres o más |

Cada hallazgo se guarda con su tipo, línea, fragmento y el líder del proyecto en `notificado_a` (RF7).

## Glosario

Los documentos de tipo `glosario` vigentes llenan `termino_glosario` con las filas de su tabla `Español | English | Definición`. Se recarga en cada corrida.

## Registro

Cada corrida queda en `ejecucion_indexacion`: origen, documentos leídos, cambiados, excluidos (entre los cambiados) y borrados, fragmentos, hallazgos, duración y estado (`ok` o `error` con el mensaje). Lo muestra el panel (RF10).
