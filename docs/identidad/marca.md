# Marca

El símbolo del asistente, qué significa y cómo se generan sus archivos.
Sale del [sistema Grafito y rosa](sistema.html). Cómo se llegó a él: [prompts del ícono](prompts-icono.md).

## Qué significa

Se lee de izquierda a derecha: de muchos repositorios, una respuesta, solo con lo que puedes leer.

- **Los dos trazos blancos que se unen.** Los repositorios de GitLab, cada uno con su documentación, se juntan en una sola consulta.
- **La píldora ámbar que no llega.** El proyecto al que no tienes acceso: el asistente sabe que existe y avisa, pero no muestra su contenido. Es el mismo ámbar del aviso en la interfaz.
- **La galleta rosa.** La respuesta: el punto único de consulta. Tiene la forma «galleta» de Material 3 Expressive y el rosa del resaltado de las citas.

## Geometría

Cuadro de 1024. Medida de la imagen de la IA (`marca/original-ia.webp`) y rehecha exacta en `scripts/marca.py`.

- Trazo de 128 con puntas redondas, y espacios de 128: bandas en y = 192, 320, 448, 576, 704 y 832.
- Arco: tramo recto desde x = 150 hasta 300 y media vuelta de radio 256 con centro en (300, 512).
- Píldora: de x = 150 a 320, en y = 512.
- Galleta: centro (683, 512), r(θ) = 242,5 (1 + 0,0636 cos 8θ).
- Ficha: la firma del sistema, esquinas de 30 % y la de abajo a la izquierda de 10 %. El símbolo ocupa el 80 %.

## Colores

| Pieza | Sobre oscuro | Sobre claro |
|---|---|---|
| Trazos | Tiza `#F7F5F7` | Grafito `#111012` |
| Píldora | Ámbar 300 `#F5D389` | Ámbar 700 `#794900` |
| Galleta | Rosa 500 `#F83894` | Rosa 500 `#F83894` |
| Fondo | Grafito `#111012` | Sin fondo |

En una tinta, todo va en `currentColor` y la galleta se separa del arco con un aire de 24.

## Archivos

En `docs/identidad/marca/`:

| Archivo | Uso |
|---|---|
| `simbolo.svg`, `simbolo-claro.svg` | El símbolo solo, sobre fondo oscuro o claro |
| `simbolo-tinta.svg` | Una tinta con `currentColor`: dentro de la interfaz, toma el color del texto |
| `icono.svg`, `icono.png` | Cuadrado a sangre de 1024 |
| `ficha.svg` | El símbolo en la ficha de la firma |
| `logo-horizontal.svg`, `logo-apilado.svg` y sus `-oscuro` | Ficha con el nombre, pasado a trazos. Sin sufijo, sobre claro. Con PNG |
| `avatar.png` | 512, para GitLab, GitHub y redes, que lo recortan en círculo |
| `movil/ios-capa.png` | La capa del símbolo sin fondo para Icon Composer (iOS 26) |
| `movil/app-store.png` | 1024 a sangre, sin transparencia |
| `movil/android-fondo.png`, `-frente.png`, `-monocromo.png` | Ícono adaptativo de Android, capas de 432 |
| `movil/play-icono.png`, `play-destacada.png` | Google Play: 512 y 1024 × 500 |
| `movil/splash.png` | Pantalla de carga de Android 12, 1152 |

En `frontend/public/`, enlazados desde `frontend/index.html`:

| Archivo | Uso |
|---|---|
| `favicon.svg`, `favicon.ico` | Pestaña del navegador. El `.ico` trae 16, 32 y 48 |
| `apple-touch-icon.png` | 180, a sangre: iOS lo redondea |
| `icon-192.png`, `icon-512.png` | Manifest, con la ficha |
| `icon-mask.png` | Manifest, maskable: el símbolo cabe en el círculo de 80 % |
| `manifest.webmanifest` | Nombre, colores e íconos de la app instalable |
| `og.png` | 1200 × 630, vista previa al compartir el enlace |
| `simbolo.svg`, `simbolo-claro.svg` | El símbolo en la interfaz, según el tema (componente `Marca`) |

## Regenerar

```sh
uv run scripts/marca.py
```

- Necesita `rsvg-convert` e ImageMagick 7.
- La letra sale de las dependencias del frontend (`pnpm install` en `frontend/`). Otra ruta: variable `FUENTE`.
- Nombre en Bricolage Grotesque 700, `opsz` 96, espaciado -0,025 em, como en la interfaz.
- Para cambiar el símbolo se cambia la geometría del script, no los archivos.

## Reglas

- No se estira, no se gira ni se cambian sus colores fuera de esta tabla.
- Sin sombras, brillos ni degradados: en iOS 26 el sistema pone el vidrio.
- Aire alrededor: la altura de la píldora, 128 de 1024.
- En la interfaz va el símbolo sin ficha: sobre el fondo de la app, la ficha sobra.
