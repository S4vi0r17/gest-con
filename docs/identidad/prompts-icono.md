# Prompts del ícono

Para generar el ícono del asistente con IA. Sale del [sistema Grafito y rosa](sistema.html) y del [brief](brief.md).
Con la imagen elegida se arman todos los tamaños para web y celular, como en los repos de LagartoSoft y Barrabás.

## Qué representa

- **§, el signo de sección.** Ya es la marca de la interfaz. Dice lo que hace el producto: cada respuesta apunta a la sección exacta de un markdown de GitLab.
- **La mitad de abajo en rosa.** Es el fragmento citado: el resaltado de la interfaz cuando se toca F1.
- **La esquina corta.** La firma del sistema: un cuadro redondeado con una esquina menos curva, abajo a la izquierda.
- **Grafito de fondo.** El tema oscuro y el color principal.

Lo que no lleva, por el brief: robot, burbuja de chat, destellos de «IA», degradado violeta a azul, libros, cerebros ni lupas.

## Colores

| Nombre | Hex | Uso en el ícono |
|---|---|---|
| Grafito 950 | `#111012` | Fondo |
| Grafito 800 | `#232226` | Profundidad suave del fondo |
| Tiza 50 | `#F7F5F7` | Mitad de arriba del § |
| Rosa 500 | `#F83894` | Mitad de abajo del § y la ficha |
| Rosa 700 | `#A4045C` | Sombra del rosa, si hace falta |

Los valores salen de los tokens OKLCH de `sistema.html`.

## Cómo usarlos

- Herramienta: ChatGPT o Gemini con generación de imágenes.
- Un prompt por conversación. Generar 2 o 3 veces cada uno.
- Prompts en inglés: los generadores responden mejor.
- Fondo para recortar: verde `#00FF00`, no magenta. El magenta se confunde con el rosa de la marca.
- Si el § se deforma, responder: `Keep the section sign § correct: two stacked S-shaped loops that interlock in the middle, like the glyph in a font.`

## 1. Ícono a sangre

El principal. Plano, para vectorizarlo después.

```
Design a premium app icon for an internal knowledge assistant that answers questions from technical documentation and always cites the exact section it comes from.

The symbol is the section sign §, drawn as a heavy, slightly condensed modern grotesque glyph, like Bricolage Grotesque ExtraBold: confident, slightly quirky curves, flat terminals. It must be a correct § with two interlocking S-shaped loops.

Color split: the upper loop is chalk white #F7F5F7, the lower loop is electric pink #F83894, as if the lower half were highlighted as a citation. The split is a clean horizontal cut at the middle of the glyph.

Background: flat graphite #111012, edge to edge.

Completely flat vector style: no gradients, no glow, no shadows, no texture, no 3D, no outlines. Big simple shapes that read at 16x16 pixels.
Square image filled edge to edge with the background: no rounded corners, no frame, no margin. The § centered, about 60% of the height. 1024x1024. No text, no other symbols.
```

## 2. Ícono con ficha

Variante con la firma del sistema. Más reconocible en tamaños chicos.

```
Design a premium app icon for an internal knowledge assistant that cites the exact section of a document in every answer.

Background: flat graphite #111012, edge to edge.

In the center, an electric pink #F83894 tile: a rounded square with three large rounded corners and one noticeably tighter corner at the bottom left (radius about one third of the others). The tile takes about 62% of the icon width.

On the tile, the section sign § in graphite #111012, drawn as a heavy, slightly condensed modern grotesque glyph, like Bricolage Grotesque ExtraBold, filling about 70% of the tile height. It must be a correct § with two interlocking S-shaped loops.

Completely flat vector style: no gradients, no glow, no shadows, no texture, no 3D, no outlines. Must read at 16x16 pixels.
Square image filled edge to edge with the background: no rounded corners on the image, no frame, no margin. 1024x1024. No text.
```

## 3. Capa para iOS 26 y Android

Apple pide capas planas y cuadradas; el sistema pone el vidrio, los reflejos y los modos oscuro, transparente y teñido. Android usa la misma capa en su ícono adaptativo.
Adjuntar la imagen elegida del 1 o del 2.

```
The attached image is our final app icon. Recreate only its foreground symbol as a flat layer for an iOS 26 Liquid Glass icon.

Do not redraw or restyle it. Keep the exact shape, proportions and colors of the symbol. Remove the graphite background.

Completely flat colors: no gradients, no shading, no highlights, no glow, no outlines.
Plain solid green #00FF00 background, edge to edge, with no green reflected on the symbol.
Centered, same size as in the attached image. Square 1024x1024, no frame, no rounded corners, no text.
```

## Después

Con la imagen elegida, el agente la vectoriza a SVG y arma todos los tamaños con un script de marca, como `marca.sh` de Barrabás:

- Web: `favicon.svg`, `favicon.ico` (16, 32 y 48), `apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png`, `icon-mask.png` (maskable) y `manifest.webmanifest`.
- Celular: capa de iOS 26, Android adaptativo (fondo, frente y monocromo de 432) y pantalla de carga.
- Variantes: claro y oscuro, una tinta con `currentColor`, avatar social e imagen de vista previa de 1200 × 630.

El § es una letra: también puede salir directo de Bricolage Grotesque, pasado a trazos. Queda exacto y sin vectorizar.
