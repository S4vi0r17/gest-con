# Diseño

Cómo se ven las pantallas. Los tokens están en `frontend/src/app.css`; se usan por nombre (`bg-acento`), nunca con un color suelto.
Estructura de las pantallas: wireframes del E4 ([interfaz del diseño](../diseno/interfaz.md)).

## Idea

La interfaz muestra de dónde sale cada respuesta. Lo que viene de los repositorios (rutas, secciones, autores, fechas y citas) va en monoespaciada; el resto, en la letra de la interfaz.

- Cada `[F#]` del texto es un botón que resalta su fuente.
- Cada fuente se lee como una referencia de repositorio: `Big Data / kafka-configuracion.md § Puertos` y `jrios → rquispe · Modificado 2026-09-18` (autor original → último editor).

## Color

| Token | Valor | Uso |
|---|---|---|
| `tinta` | `#18222E` | Texto principal |
| `pizarra` | `#4A5868` | Texto secundario y etiquetas |
| `tenue` | `#7B8794` | Metadatos y ayudas |
| `linea` | `#D9DFE6` | Bordes |
| `fondo` | `#F3F5F7` | Fondo de la app |
| `superficie` | `#FFFFFF` | Tarjetas y formularios |
| `acento` | `#12667A` | Acciones, enlaces y citas. El único color de marca |
| `ambar` | `#9A5A06` | Antigüedad, aviso de acceso restringido y estrellas |
| `error` | `#B3261E` | Solo errores |

## Letra

| Rol | Familia |
|---|---|
| Interfaz | IBM Plex Sans 400, 500 y 600 |
| Repositorio: rutas, secciones, citas, metadatos, latencias | IBM Plex Mono 400 y 500 |

Las fuentes van dentro del proyecto (`@fontsource`): la demo funciona sin internet.

## Reglas

- Una sola acción principal por pantalla, en `acento`.
- Toda pantalla tiene estado de carga, vacío y error. El error dice qué pasó y qué hacer.
- La respuesta del asistente lleva la etiqueta de IA. La abstención no, porque no la escribe el LLM.
- Sin emojis: los íconos son SVG en línea.
- Primero celular: los filtros se pliegan bajo «Filtros».
- Foco visible con teclado y animaciones apagadas si el sistema pide menos movimiento.
- Textos en `frontend/src/lib/textos.ts`, en español e inglés. Ningún texto de interfaz escrito directo en un componente.

## Capturas

`node scripts/captura.mjs <url> <salida.png> [ancho] [alto] [--usuario u] [--js "código"]` saca una captura con Chrome sin ventana. Sirve para revisar una pantalla y para las evidencias del informe. Requiere Node 22 o más y Google Chrome en la máquina.

```sh
node scripts/captura.mjs 'http://localhost:5173/#/preguntar' preguntar.png 1280 820 --usuario maldana
node scripts/captura.mjs 'http://localhost:5173/#/preguntar' movil.png 390 844 --usuario maldana
```
