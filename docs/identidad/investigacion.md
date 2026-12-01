# Investigación de tendencias

Búsquedas del 2026-11-30 para el rediseño. Sigue al [brief](brief.md). Casi todas las fuentes son blogs de agencias o de producto: se toman como opinión salvo donde se indica un estudio.

## Lo que se aplica a este producto

| Hallazgo | Qué se hace con él |
|---|---|
| Interfaces calmadas: el color señala, no grita. Linear rediseñó en marzo de 2026 para «escanear mejor y mantener el foco»: menos íconos, barra lateral atenuada, menos bordes | El color se reserva para citas, estados y la acción principal |
| Grises teñidos en vez de gris puro: croma de 0,005 a 0,015 hacia el tono de marca, en OKLCH | Neutros teñidos hacia el tono del acento |
| OKLCH no predice el contraste: hay que medirlo. WCAG 2 (4,5:1) es la norma; APCA ayuda a afinar el oscuro | Contraste calculado en la página, en los dos temas |
| Neo-grotescas reemplazan a las geométricas en producto. Fuentes variables como base | Letras: Geist, Mona Sans, Inter, Atkinson Hyperlegible Next, entre otras |
| Material 3 Expressive: Google reporta, con eye-tracking en 10 apps, que los elementos clave se encuentran hasta 4 veces más rápido. Es un estudio interno, no revisado por pares | La acción principal y las citas deben ser inconfundibles |
| Liquid Glass: críticas de legibilidad y contraste bajo WCAG en pantallas con transparencia | Si hay cristal, solo en lo que flota; el texto, siempre sobre sólido |
| La IA «sale del chat»: interfaces operativas, transparencia por divulgación progresiva | Nada de burbujas: la respuesta es un documento con sus fuentes al lado |
| Perplexity: marcas numeradas en el texto que no cortan la lectura y fuentes que se abren por capas. Riesgo: citas que dan credibilidad a lo no verificado | Citas en línea, fuente expandible y la validación de citas del backend detrás |
| Señales de diseño genérico de IA: índigo o violeta por defecto, tarjetas redondeadas con sombra en todo, borde de color en un costado de la tarjeta | Ninguno de esos recursos |
| Oscuro contra claro: los estudios controlados favorecen el claro para leer, sobre todo con luz ambiente. En oscuro, evitar el negro puro; un fondo como `#15202B` fue el más rápido en un estudio en móvil | Claro por defecto; oscuro con fondo azul pizarra, no negro |
| shadcn-svelte soporta Tailwind 4 y Svelte 5; tokens en pares (`card` y `card-foreground`), valores en OKLCH, claro y oscuro con los mismos nombres y `@theme inline` | Tokens semánticos con los nombres de shadcn |

## Fuentes

Tendencias generales:

- [Figma: tendencias de diseño web 2026](https://www.figma.com/resource-library/web-design-trends/)
- [Lummi: tendencias de interfaz 2026](https://www.lummi.ai/blog/ui-trends-2026)
- [Updivision: color en interfaces 2026](https://updivision.com/blog/post/ui-color-trends-to-watch-in-2026)
- [Recursion: paleta moderna 2026](https://www.recursion.agency/blog/ui-color-trends-2026)
- [Made Good Designs: tendencias 2026](https://madegooddesigns.com/ui-design-trends-2026/)

Referencias de producto:

- [Linear: cambios de la interfaz del 2026-03-12](https://linear.app/changelog/2026-03-12-ui-refresh)
- [Linear: detrás del último rediseño](https://linear.app/now/behind-the-latest-design-refresh)
- [Teardown de las citas de Perplexity](https://ai-design-patterns.pages.dev/teardowns/perplexity/citations)

Interfaces de IA:

- [GoodBarber: la IA sale del chat](https://www.goodbarber.com/blog/design-trends-2026-ai-leaves-the-chat-the-design-system-makes-the-rule-a1608/)
- [AI Accelerator Institute: 7 arquitecturas más allá del chatbot](https://www.aiacceleratorinstitute.com/nobody-wants-another-chatbot-7-interface-architectures-worth-building/)
- [Agentic Design: patrones de interfaz](https://agentic-design.ai/patterns/ui-ux-patterns)

Diseño genérico de IA:

- [Built In: la IA hace que el mal diseño parezca suficiente](https://builtin.com/articles/ai-design-slop-era)
- [Creative Bloq: todo se ve igual](https://www.creativebloq.com/ai/everything-looks-the-same-now-what)
- [UX Collective: cómo quitarle el aspecto de IA a un diseño](https://uxdesign.cc/how-to-de-slopify-your-designs-4c40c57c1dc9)

Estudios y evidencia:

- [Google: investigación de Material 3 Expressive](https://design.google/library/expressive-material-design-google-research)
- [Dezeen: 46 estudios y 18 000 participantes de M3 Expressive](https://www.dezeen.com/2025/05/28/google-ushers-in-age-of-expressive-interfaces-with-material-design-update/amp/)
- [Nielsen Norman Group: Liquid Glass](https://nngroup.com/articles/liquid-glass)
- [Infinum: accesibilidad de Liquid Glass](https://infinum.com/blog/apples-ios-26-liquid-glass-sleek-shiny-and-questionably-accessible/)
- [Nielsen Norman Group: modo oscuro](https://www.nngroup.com/articles/dark-mode/)
- [PubMed: legibilidad, polaridad y luz ambiente](https://pubmed.ncbi.nlm.nih.gov/28166901/)
- [Material Design: legibilidad según el modo](https://material.io/blog/readability-research)

Color y letra:

- [Evil Martians: el ecosistema OKLCH](https://evilmartians.com/chronicles/exploring-the-oklch-ecosystem-and-its-tools)
- [UX Collective: la luminosidad OKLCH no predice el contraste](https://uxdesign.cc/stop-using-oklch-lightness-for-your-color-scale-02025deca49d)
- [Ubuntu: paletas inspiradas en APCA](https://ubuntu.com/blog/generating-color-palettes-for-design-systems-inspired-by-apca)
- [Made Good Designs: tendencias de letra 2026](https://madegooddesigns.com/font-trends-2026/)
- [Creative Boom: 15 tipografías de 2026](https://www.creativeboom.com/the-edit/15-typefaces-designers-cant-stop-using-or-admiring-in-2026/)
- [shadcn-svelte: temas](https://shadcn-svelte.com/docs/theming)
- [shadcn-svelte: migración a Tailwind 4](https://shadcn-svelte.com/docs/migration/tailwind-v4)
