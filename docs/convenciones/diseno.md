# Diseño

Cómo se ven y se mueven las pantallas. El sistema completo, con celular, web, contraste y CSS, está en [sistema Grafito y rosa](../identidad/sistema.html) (dirección Expresiva). Los tokens viven en `frontend/src/app.css` y coinciden uno a uno con esa página.

## Idea

Grafito sereno para leer y trabajar; rosa eléctrico solo en lo que importa: las fuentes, las citas y lo que pide atención. Formas amplias y movimiento con resorte, como Material 3 Expressive.

## Color

Tres capas. Las pantallas usan solo los semánticos (`bg-card`, `text-muted-foreground`), nunca un primitivo ni un color suelto.

| Capa | Ejemplos | Uso |
|---|---|---|
| Primitivos, con nombre de material | `grafito-950`, `tiza-50`, `rosa-500`, `ambar-100` | Solo dentro de `app.css` |
| Semánticos, con nombres de shadcn | `background`, `card`, `primary`, `muted`, `accent`, `destructive`, `input`, `ring`, `warning` | Todas las pantallas |
| De componente | `cita`, `resalte` | Marcas F#, número de cada fuente y estrellas |

- La acción principal va en `primary` (grafito). El rosa (`resalte`) nunca es un botón.
- Ámbar (`warning`) para el aviso de acceso restringido y la antigüedad. Rojo (`destructive`) solo para errores.
- Todo estado lleva texto: el color nunca habla solo.
- Contraste medido en los dos temas: texto 4,5:1, bordes de campo 3:1.

## Letra

| Rol | Familia |
|---|---|
| Títulos y la pregunta (`font-display`) | Bricolage Grotesque |
| Texto e interfaz (`font-sans`) | Figtree |
| Números, fechas, rutas y F# (`font-mono`) | Geist Mono |

Base de 17 px en porcentaje (`html { font-size: 106.25% }`). Nada menor a 14 px. Fuentes incluidas con `@fontsource-variable`: la demo funciona sin internet.

## Forma

| Radio | Valor | Dónde |
|---|---|---|
| `rounded-sm` | 10 px | Campos, citas |
| `rounded-md` | 16 px | Botones, avisos, fuente abierta |
| `rounded-lg` | 24 px | Tarjetas |
| `rounded-xl` | 32 px | Contenedor de la respuesta y formularios |
| `rounded-full` | Píldora | Fuentes, navegación, caja de pregunta, ejemplos |

Controles de 44 a 48 px de alto. Etiquetas siempre visibles. Todo lo que se presiona muestra la mano (`cursor: pointer`, regla base en `app.css`).

## Movimiento

Expresivo: casi todo lo que cambia se mueve, y siempre con el mismo resorte (`--ease-resorte`, un `linear()` con rebote corto).
Lo que sale es rápido (150 ms, `--ease-suave`); lo que entra rebota (450 a 700 ms).
Con CSS (`@starting-style`, `linear()`, View Transitions) y, cuando hace falta medir, unas líneas de JavaScript. Sin librerías.

Las piezas:

| Pieza | Qué hace |
|---|---|
| `entra-resorte` | Lo que aparece sube con resorte; `style:--i={i}` escalona una lista cada 90 ms |
| `salta` | Lo pequeño que aparece (la marca de la casilla, una estrella) salta desde chico; `--i` escalona cada 50 ms |
| `presionable` | Al presionar se hunde rápido a 95 % y al soltar vuelve con resorte. La forma no cambia |
| `latido` | La fuente elegida late una vez con el anillo rosa |
| `conTransicion` (`lib/transicion.ts`) | Cambio de pantalla, entrar y salir: la cabecera queda y el contenido viejo se va mientras el nuevo sube |

Dónde se usa:

| Momento | Movimiento |
|---|---|
| Entrar, cambiar de pantalla, salir | `conTransicion` |
| Navegación de la cabecera | La pastilla oscura se desliza al enlace activo y cambia de ancho con el idioma |
| Idioma | La pastilla clara se desliza; los textos que cambian se enfocan en ola de arriba abajo |
| Tema | El tema nuevo se abre en círculo desde su botón |
| Botones, enlaces, fuentes, ejemplos, estrellas, casillas | `presionable` |
| Casilla | La marca salta |
| Estrellas | Al valorar, saltan en ola |
| Select | El menú entra con resorte desde el campo; la flecha gira |
| Filtros del celular | El desplegable mide su alto con resorte (`::details-content`); la flecha gira |
| Zona de arrastre | Crece a 102 % con resorte mientras se arrastra un archivo |
| Respuesta, fuentes, aviso, pie | `entra-resorte`, escalonados |
| Mensajes de estado y error | `entra-resorte` |
| Fuente elegida | `latido` |

No se mueve:

- El texto de la respuesta mientras se escribe: solo crece.
- Nada en bucle, salvo el cursor y el esqueleto mientras se espera.
- Las filas de una lista (usuarios del login): cambian de fondo, no se hunden.
- Sin parallax ni animación al desplazarse.
- Con «reducir movimiento» del sistema, todo queda quieto: CSS y JavaScript lo respetan.

Una pantalla nueva usa estas piezas. Si necesita otra, se agrega aquí y en la página del sistema.

## Marca

- En la interfaz va el símbolo Convergencia, no la ficha: `frontend/public/simbolo-claro.svg` en el tema claro y `simbolo.svg` en el oscuro (componente `Marca`).
- 32 px de alto en la cabecera; 64 px con el nombre al lado en el login.
- Qué significa, colores y archivos para web y celular: [marca](../identidad/marca.md).

## Componentes

- shadcn-svelte en `frontend/src/lib/components/ui/`: Button, Checkbox, Label, Select y Skeleton, ajustados al sistema. Nada de controles nativos del navegador a la vista: un `<select>` se hace con Select.
- Un botón deshabilitado no se aclara con opacidad: pasa a `muted` con texto `muted-foreground`, que se lee igual en los dos temas. Así se ve «Publicar» mientras quedan marcadores.
- Navegación: en el celular van etiquetas cortas («Subir», «Panel») y «Salir» es un ícono, para que todo quepa sin desplazar la navegación. La navegación no lleva `overflow`: recortaría el rebote de la pastilla en el primer y el último enlace.
- Mientras se escribe la respuesta, el cursor sigue a la última palabra (`.escribiendo` en `app.css`).
- Lo propio del asistente (respuesta, fuente, filtros, estrellas) está en `frontend/src/componentes/` y usa los tokens.
- Tema claro, oscuro o del sistema con `mode-watcher`. Íconos SVG de `@lucide/svelte`; sin emojis.
- Textos en `frontend/src/lib/textos.ts`, en español e inglés. Ningún texto de interfaz escrito directo en un componente.

## Capturas

`node scripts/captura.mjs <url> <salida.png> [ancho] [alto] [--usuario u] [--js "código"]` saca una captura con Chrome sin ventana. Sirve para revisar una pantalla y para las evidencias del informe. Requiere Node 22 o más y Google Chrome en la máquina.

```sh
node scripts/captura.mjs 'http://localhost:5173/preguntar' preguntar.png 1280 820 --usuario maldana
node scripts/captura.mjs 'http://localhost:5173/preguntar' oscuro.png 390 844 --usuario maldana --js "document.documentElement.classList.add('dark')"
```

Cada cambio de pantalla se revisa en 1280 × 820 y 390 × 844, en los dos temas.

Con salida `.pdf`, el script imprime la página con su `@page`. Así se regenera el PDF del sistema:

```sh
node scripts/captura.mjs "file://$PWD/docs/identidad/sistema.html" docs/identidad/sistema.pdf --esperar 2500 --js 'document.documentElement.dataset.theme="dark"'
```
