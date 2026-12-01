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
| `latiendo` | Late una vez con el anillo rosa (keyframe `latido`). Para repetirlo se quita y se vuelve a poner la clase |
| Barra de avance | El relleno crece con resorte (`transition-[width]` con `--ease-resorte`) |
| `conTransicion` (`lib/transicion.ts`) | Cambio de pantalla, entrar y salir: la cabecera queda y el contenido viejo se va mientras el nuevo sube |

Dónde se usa:

| Momento | Movimiento |
|---|---|
| Entrar, cambiar de pantalla, salir | `conTransicion` |
| Navegación de la cabecera | La pastilla oscura se desliza al enlace activo y cambia de ancho con el idioma |
| Idioma | La pastilla clara se desliza; los textos que cambian suben y aparecen en ola de arriba abajo, sin desenfoque |
| Tema | El tema nuevo se abre en círculo desde su botón |
| Botones, enlaces, fuentes, ejemplos, estrellas, casillas | `presionable` |
| Casilla | La marca salta |
| Estrellas | Al valorar, saltan en ola |
| Select | El menú entra con resorte desde el campo; la flecha gira |
| Filtros del celular | El desplegable mide su alto con resorte (`::details-content`); la flecha gira |
| Zona de arrastre | Crece a 102 % con resorte mientras se arrastra un archivo |
| Respuesta, fuentes, aviso, pie | `entra-resorte`, escalonados |
| Mensajes de estado y error | `entra-resorte` |
| Fuente elegida | `latiendo` |
| Editor de borrador: entrada | Título, herramientas, editor y vista previa con `entra-resorte`, escalonados |
| Editor de borrador: avance | La barra crece con resorte; el número de completados `salta` cada vez que cambia |
| Editor de borrador: listo | El ✓ `salta`, la barra se llena y «Publicar» hace `latiendo` una vez |
| Editor de borrador: ir al siguiente | Las dos ventanas van al marcador (en el celular, la página) y el marcador hace `latiendo` en la vista previa |
| Panel: entrada | Métricas, tarjetas de vacíos y de reportes y tablas con `entra-resorte`, escalonadas |
| Panel: redactar borrador | Mientras la IA escribe, la tarjeta del vacío muestra un esqueleto, como la respuesta en Preguntar |
| Editor de borrador: publicado | `conTransicion`, como un cambio de pantalla; el ✓ rosa `salta` y el resto entra escalonado |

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
- Se desplaza la página, con la barra nativa. Una caja de texto crece con su contenido (`field-sizing-content`) y un fragmento se muestra entero. Excepciones, todas sin barra visible: el editor de borradores en pantallas anchas (dos ventanas redondas que se desplazan por dentro), las tablas anchas en el celular y los bloques de código.
- Nada pasa por debajo de otra cosa: no hay elementos fijos sobre el contenido, así nada queda rebanado.
- Nada recto dentro de una forma redonda: ni una barra de desplazamiento dentro de una caja, ni un resaltado que se corta en recto al cambiar de línea (`box-decoration-clone` en marcadores y código), ni contenido que choca contra una esquina.
- Sin desenfoques ni desvanecidos: lo expresivo está en la forma, el color y el resorte, como en Material 3 Expressive.
- El texto de la interfaz no se selecciona. Se selecciona lo que se copia: campos, respuestas (`.prosa`), código, fragmentos y rutas de archivos (`select-text`). La selección se pinta con el rosa al 35 %.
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
