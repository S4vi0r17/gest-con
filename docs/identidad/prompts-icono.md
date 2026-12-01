# Prompts del ícono

Para generar el ícono del asistente con IA. Sale del [sistema Grafito y rosa](sistema.html), del [brief](brief.md) y del [contexto](../diseno/contexto.md).
Con la imagen elegida se arman todos los tamaños para web y celular, como en los repos de LagartoSoft y Barrabás.

## Qué representa

Lo que solo tiene este proyecto:

- **Muchos repositorios, un punto de consulta.** La documentación está repartida en los repositorios de GitLab; el asistente la junta en una respuesta.
- **Solo lo que puedes leer.** Si hay algo relevante en un proyecto sin acceso, avisa sin mostrarlo. En la interfaz ese aviso es ámbar.
- **La fuente exacta.** Cada respuesta cita el documento y la sección de donde sale.
- **Red de telecomunicaciones.** El área opera nodos y señales: la línea y el nodo son su lenguaje.

Lo que no lleva, por el brief: robot, burbuja de chat, destellos de «IA», degradado violeta a azul, libros, cerebros ni lupas.

Se descartó el §: es un signo genérico, de leyes y normas, y en la prueba se leía como una S o un 8.

## Conceptos

| Concepto | Qué se ve | Qué dice |
|---|---|---|
| **Convergencia** (recomendado) | Tres ramas que bajan y se unen en un nodo rosa. Una de las tres, ámbar y punteada | Varios repositorios dan una respuesta; uno no se muestra porque no tienes acceso |
| **Línea citada** | Un bloque de líneas de texto; una sola en rosa, con un nodo en su extremo | La respuesta sale de esa línea exacta |

## Colores

| Nombre | Hex | Uso en el ícono |
|---|---|---|
| Grafito 950 | `#111012` | Fondo |
| Tiza 50 | `#F7F5F7` | Ramas y líneas |
| Rosa 500 | `#F83894` | El nodo y la línea citada |
| Ámbar 300 | `#F5D389` | La rama sin acceso |

Los valores salen de los tokens OKLCH de `sistema.html`.
Forma de la dirección Expresiva: trazos gruesos, puntas redondas, curvas amplias.

## Cómo usarlos

- Herramienta: ChatGPT o Gemini con generación de imágenes.
- Un prompt por conversación. Generar 2 o 3 veces cada uno.
- Prompts en inglés: los generadores responden mejor.
- Fondo para recortar: verde `#00FF00`, no magenta. El magenta se confunde con el rosa de la marca.

## 1. Convergencia

```
Design a premium app icon for an internal knowledge assistant. It reads the technical documentation spread across many separate code repositories and turns it into one answer, using only the repositories the person is allowed to read.

The symbol: three thick lines with fully rounded ends start at the top of the icon, evenly spaced, and flow down with smooth wide curves until they merge into a single filled circle near the bottom, like branches merging in a version-control graph or links reaching a network node.
- The left and right lines are chalk white #F7F5F7.
- The middle line is amber #F5D389 and dashed with rounded dashes: a source that exists but is not shown.
- The merge node is a filled electric pink #F83894 circle, clearly larger than the line width.
All lines share the same thick stroke, about 7% of the icon width. Geometric, bold, friendly, like Material 3 Expressive.

Background: flat graphite #111012, edge to edge.

Completely flat vector style: no gradients, no glow, no shadows, no texture, no 3D, no outlines. Few big shapes that still read at 32x32 pixels.
Square image filled edge to edge with the background: no rounded corners, no frame, no margin. The symbol centered, filling about 60% of the height. 1024x1024. No text, no letters, no robot, no chat bubble, no sparkles, no book, no brain, no magnifying glass.
```

## 2. Línea citada

```
Design a premium app icon for an internal knowledge assistant that answers from technical documentation and always points to the exact line its answer comes from.

The symbol: four thick horizontal bars with fully rounded ends, stacked like lines of text in a document, left aligned, with slightly different lengths.
- Three bars are chalk white #F7F5F7.
- The third bar is electric pink #F83894 and is the longest: it continues to the right and ends in a filled pink circle, like a cited line connected to a node.
All bars share the same thickness, about 8% of the icon width, with generous equal gaps. Geometric, bold, friendly, like Material 3 Expressive.

Background: flat graphite #111012, edge to edge.

Completely flat vector style: no gradients, no glow, no shadows, no texture, no 3D, no outlines. Few big shapes that still read at 32x32 pixels.
Square image filled edge to edge with the background: no rounded corners, no frame, no margin. The symbol centered, filling about 60% of the width. 1024x1024. No text, no letters, no robot, no chat bubble, no sparkles, no book, no brain, no magnifying glass.
```

## 3. Capa para iOS 26 y Android

Apple pide capas planas y cuadradas; el sistema pone el vidrio, los reflejos y los modos oscuro, transparente y teñido. Android usa la misma capa en su ícono adaptativo.
Adjuntar la imagen elegida del 1 o del 2.

```
The attached image is our final app icon. Recreate only its foreground symbol as a flat layer for an iOS 26 Liquid Glass icon.

Do not redraw or restyle it. Keep the exact shapes, proportions and colors of the symbol. Remove the graphite background.

Completely flat colors: no gradients, no shading, no highlights, no glow, no outlines.
Plain solid green #00FF00 background, edge to edge, with no green reflected on the symbol.
Centered, same size as in the attached image. Square 1024x1024, no frame, no rounded corners, no text.
```

## 4. Convergencia expresiva

El elegido. Corrige la primera prueba de Convergencia: líneas delgadas, se leía como una Y y el ámbar se perdía a 32 px.

```
Design a bold app icon in Google's Material 3 Expressive style.

Composition, horizontal: on the left, two very thick chalk white #F7F5F7 strokes with fully rounded ends, one starting at the top left and one at the bottom left. They curve smoothly to the right and merge into a large electric pink #F83894 "cookie" shape on the right: a circle with 8 soft rounded scallops, like the Material 3 Expressive shape library. Between them, on the left, a short thick amber #F5D389 pill points toward the cookie but stops well before it, with a clear gap.

Strokes about 10% of the icon width. The cookie about 30% of the icon width. Everything thick, full and friendly; it must read at 32x32 pixels.

Background: perfectly flat graphite #111012, edge to edge, no texture, no noise.
Completely flat vector: no gradients, no glow, no shadows, no outlines, no 3D.
Square 1024x1024, no rounded corners, no frame. The symbol centered, filling about 65% of the width. No text.
```

## Después

La imagen elegida se rehízo exacta en `scripts/marca.py`, que genera todos los archivos. Significado, archivos y reglas en [marca](marca.md).
