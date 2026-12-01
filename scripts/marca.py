# /// script
# requires-python = ">=3.14"
# dependencies = ["fonttools", "brotli", "uharfbuzz"]
# ///
"""Genera todas las imágenes de la marca desde la geometría del símbolo.

Uso: uv run scripts/marca.py
Necesita rsvg-convert e ImageMagick 7 (magick), y las dependencias del frontend instaladas:
la letra sale de node_modules. Otra ruta para la letra: variable FUENTE.
Detalle en docs/identidad/marca.md.
"""

import io
import json
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

RAIZ = Path(__file__).resolve().parent.parent
MARCA = RAIZ / 'docs/identidad/marca'
MOVIL = MARCA / 'movil'
WEB = RAIZ / 'frontend/public'
LETRAS = RAIZ / 'frontend/node_modules/@fontsource-variable/bricolage-grotesque/files'
FUENTE = os.environ.get('FUENTE') or str(LETRAS / 'bricolage-grotesque-latin-standard-normal.woff2')

# Primitivos de docs/identidad/sistema.html, en hex
GRAFITO = '#111012'
GRAFITO_300 = '#B0ACB1'
TIZA = '#F7F5F7'
ROSA = '#F83894'
AMBAR = '#F5D389'
AMBAR_OSCURO = '#794900'

NOMBRE = 'Asistente de conocimiento'
LEMA = 'Pregunta en español o inglés. Responde con la fuente.'

# Geometría en un cuadro de 1024, medida del original de la IA (original-ia.webp).
# Trazo de 128 y espacios de 128: bandas en y = 192, 320, 448, 576, 704 y 832.
TRAZO = 128
ARCO = 'M150 256H300A256 256 0 0 1 300 768H150'  # dos repositorios que se unen
PILDORA = 'M150 512H320'  # el repositorio sin acceso: no llega
CAJA = (86, 192, 855, 640)  # x, y, ancho y alto del símbolo
LEJANO = 507  # distancia del centro del cuadro al punto más lejano del símbolo
EN_FICHA = 0.8  # el símbolo dentro de la ficha redondeada


def galleta(cx=683, cy=512, radio=242.5, hondo=0.0636, lobulos=8, puntos=64):
    """La respuesta: «galleta» de Material 3 Expressive, r(θ) = R (1 + h cos 8θ), en Bézier."""
    p = []
    for i in range(puntos):
        t = 2 * math.pi * i / puntos
        r = radio * (1 + hondo * math.cos(lobulos * t))
        p.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    d = f'M{n(p[0][0])} {n(p[0][1])}'
    for i in range(puntos):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % puntos], p[(i + 2) % puntos]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} {n(p2[0])} {n(p2[1])}'
    return d + 'Z'


# Nombres cortos en la geometría (x, y, r, t, n): es la notación de las fórmulas y de los paths SVG
def n(valor):
    return f'{valor:.1f}'.rstrip('0').rstrip('.')


GALLETA = galleta()


def simbolo(trazos=TIZA, pildora=AMBAR, nodo=ROSA, tinta=False):
    """El símbolo en el cuadro de 1024. En una tinta, la galleta se separa del arco con un aire."""
    if tinta:
        return (
            f'<mask id="aire"><rect width="1024" height="1024" fill="#fff"/>'
            f'<path d="{GALLETA}" stroke="#000" stroke-width="48"/></mask>'
            f'<g fill="none" stroke="currentColor" stroke-width="{TRAZO}" stroke-linecap="round">'
            f'<path d="{ARCO}" mask="url(#aire)"/><path d="{PILDORA}"/></g>'
            f'<path d="{GALLETA}" fill="currentColor"/>'
        )
    return (
        f'<g fill="none" stroke-width="{TRAZO}" stroke-linecap="round">'
        f'<path d="{ARCO}" stroke="{trazos}"/><path d="{PILDORA}" stroke="{pildora}"/></g>'
        f'<path d="{GALLETA}" fill="{nodo}"/>'
    )


def escala(contenido, factor, cx=512, cy=512):
    """El símbolo reducido alrededor del centro del cuadro."""
    return f'<g transform="translate({n(cx)} {n(cy)}) scale({factor}) translate(-512 -512)">{contenido}</g>'


def ficha(lado, x=0, y=0):
    """La firma del sistema: cuadro redondeado con la esquina de abajo a la izquierda más corta."""
    r, c = 0.3 * lado, 0.1 * lado
    return (
        f'<path d="M{n(x + r)} {n(y)}H{n(x + lado - r)}A{n(r)} {n(r)} 0 0 1 {n(x + lado)} {n(y + r)}'
        f'V{n(y + lado - r)}A{n(r)} {n(r)} 0 0 1 {n(x + lado - r)} {n(y + lado)}'
        f'H{n(x + c)}A{n(c)} {n(c)} 0 0 1 {n(x)} {n(y + lado - c)}'
        f'V{n(y + r)}A{n(r)} {n(r)} 0 0 1 {n(x + r)} {n(y)}Z" fill="{GRAFITO}"/>'
    )


def svg(contenido, ancho=1024, alto=1024, caja=None):
    caja = caja or f'0 0 {ancho} {alto}'
    cabeza = f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="{caja}">'
    return f'{cabeza}{contenido}</svg>\n'


def fondo(color=GRAFITO, ancho=1024, alto=1024):
    return f'<rect width="{ancho}" height="{alto}" fill="{color}"/>'


# Letra pasada a trazos: los archivos no dependen de la fuente instalada


class Pluma:
    """Pasa un glifo a un path SVG. Los métodos en inglés los pide el protocolo de plumas de fontTools."""

    def __init__(self, x, y, factor):
        self.x, self.y, self.f, self.d = x, y, factor, []

    def p(self, punto):
        return f'{n(self.x + punto[0] * self.f)} {n(self.y - punto[1] * self.f)}'

    def moveTo(self, a):
        self.d.append(f'M{self.p(a)}')

    def lineTo(self, a):
        self.d.append(f'L{self.p(a)}')

    def qCurveTo(self, a, b):
        self.d.append(f'Q{self.p(a)} {self.p(b)}')

    def curveTo(self, a, b, c):
        self.d.append(f'C{self.p(a)} {self.p(b)} {self.p(c)}')

    def closePath(self):
        self.d.append('Z')


def cargar_letra():
    if not Path(FUENTE).exists():
        raise SystemExit(
            f'Falta la letra {FUENTE}. Instala las dependencias del frontend o indica otra ruta en FUENTE.'
        )
    ttf = io.BytesIO()
    letra = TTFont(FUENTE)
    letra.flavor = None
    letra.save(ttf)
    return hb.Font(hb.Face(hb.Blob(ttf.getvalue())))


LETRA = cargar_letra()
UPEM = LETRA.face.upem


def texto(cadena, tamano, peso=700, espaciado=-0.025):
    """Devuelve (ancho, alto de mayúscula, función que dibuja en x e y de la línea base)."""
    LETRA.set_variations({'wght': peso, 'opsz': min(96, tamano)})
    buffer = hb.Buffer()
    buffer.add_str(cadena)
    buffer.guess_segment_properties()
    hb.shape(LETRA, buffer, {'kern': True, 'liga': True})
    factor = tamano / UPEM
    extra = espaciado * tamano
    glifos = list(zip(buffer.glyph_infos, buffer.glyph_positions, strict=True))
    ancho = sum(p.x_advance * factor + extra for _, p in glifos) - extra
    mayuscula = LETRA.get_glyph_extents(LETRA.get_nominal_glyph(ord('H'))).y_bearing * factor

    def dibujar(x, y, color):
        LETRA.set_variations({'wght': peso, 'opsz': min(96, tamano)})
        partes = []
        for info, pos in glifos:
            pluma = Pluma(x + pos.x_offset * factor, y - pos.y_offset * factor, factor)
            LETRA.draw_glyph_with_pen(info.codepoint, pluma)
            partes.append(''.join(pluma.d))
            x += pos.x_advance * factor + extra
        return f'<path d="{"".join(partes)}" fill="{color}"/>'

    return ancho, mayuscula, dibujar


def logo_horizontal(color):
    lado, aire, tam = 256, 72, 120
    ancho, alto, dibujar = texto(NOMBRE, tam)
    total = lado + aire + ancho
    contenido = (
        ficha(lado)
        + escala(simbolo(), EN_FICHA * lado / 1024, lado / 2, lado / 2)
        + dibujar(lado + aire, (lado + alto) / 2, color)
    )
    return svg(contenido, math.ceil(total), lado)


def logo_apilado(color):
    lado, aire, tam = 320, 64, 104
    ancho, alto, dibujar = texto(NOMBRE, tam)
    total = max(lado, ancho)
    contenido = (
        ficha(lado, (total - lado) / 2)
        + escala(simbolo(), EN_FICHA * lado / 1024, total / 2, lado / 2)
        + dibujar((total - ancho) / 2, lado + aire + alto, color)
    )
    return svg(contenido, math.ceil(total), math.ceil(lado + aire + alto))


def vista_previa(ancho, alto):
    """Imagen para compartir el enlace (1200 × 630) y la destacada de Google Play (1024 × 500)."""
    factor = alto * 0.3 / CAJA[3]
    ancho_simbolo = CAJA[2] * factor
    aire = alto * 0.09
    a1, _, nombre = texto(NOMBRE, alto * 0.082)
    a2, m2, lema = texto(LEMA, alto * 0.04, peso=400, espaciado=0)
    x = (ancho - ancho_simbolo - aire - max(a1, a2)) / 2
    tx = x + ancho_simbolo + aire
    cy = alto / 2
    centro_caja = CAJA[0] + CAJA[2] / 2
    contenido = (
        fondo(GRAFITO, ancho, alto)
        + escala(simbolo(), round(factor, 4), x + ancho_simbolo / 2 + (512 - centro_caja) * factor, cy)
        + nombre(tx, cy - alto * 0.025, TIZA)
        + lema(tx, cy + alto * 0.035 + m2, GRAFITO_300)
    )
    return svg(contenido, ancho, alto)


def escribir(ruta, contenido):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(contenido)


def png(origen, destino, ancho, alto=None):
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ['rsvg-convert', '-w', str(ancho), '-h', str(alto or ancho), str(origen), '-o', str(destino)],
        check=True,
    )


def magick(*argumentos):
    subprocess.run(['magick', *map(str, argumentos)], check=True)


def main():
    temporal = Path(tempfile.mkdtemp())
    x, y, w, h = CAJA

    print('Símbolo')
    escribir(MARCA / 'simbolo.svg', svg(simbolo(), w, h, f'{x} {y} {w} {h}'))
    escribir(MARCA / 'simbolo-claro.svg', svg(simbolo(GRAFITO, AMBAR_OSCURO), w, h, f'{x} {y} {w} {h}'))
    escribir(MARCA / 'simbolo-tinta.svg', svg(simbolo(tinta=True), w, h, f'{x} {y} {w} {h}'))
    # La interfaz usa el símbolo según el tema: claro sobre fondo claro y el normal sobre oscuro
    escribir(WEB / 'simbolo.svg', svg(simbolo(), w, h, f'{x} {y} {w} {h}'))
    escribir(WEB / 'simbolo-claro.svg', svg(simbolo(GRAFITO, AMBAR_OSCURO), w, h, f'{x} {y} {w} {h}'))

    print('Ícono')
    escribir(MARCA / 'icono.svg', svg(fondo() + simbolo()))
    escribir(MARCA / 'ficha.svg', svg(ficha(1024) + escala(simbolo(), EN_FICHA)))
    png(MARCA / 'icono.svg', MARCA / 'icono.png', 1024)

    print('Logos')
    for nombre, color in (('', GRAFITO), ('-oscuro', TIZA)):
        for forma, crear in (('horizontal', logo_horizontal), ('apilado', logo_apilado)):
            ruta = MARCA / f'logo-{forma}{nombre}.svg'
            escribir(ruta, crear(color))
            png_ancho = 1600 if forma == 'horizontal' else 1000
            # Sin alto: el logo no es cuadrado y conserva su proporción (png() hace cuadrados)
            subprocess.run(
                ['rsvg-convert', '-w', str(png_ancho), str(ruta), '-o', str(ruta.with_suffix('.png'))],
                check=True,
            )

    print('Web')
    escribir(WEB / 'favicon.svg', svg(ficha(1024) + escala(simbolo(), EN_FICHA), 32, 32, '0 0 1024 1024'))
    for lado in (16, 32, 48):
        png(WEB / 'favicon.svg', temporal / f'favicon-{lado}.png', lado)
    magick(temporal / 'favicon-16.png', temporal / 'favicon-32.png', temporal / 'favicon-48.png', WEB / 'favicon.ico')
    png(MARCA / 'ficha.svg', WEB / 'icon-192.png', 192)
    png(MARCA / 'ficha.svg', WEB / 'icon-512.png', 512)
    # El sistema redondea el apple-touch-icon y lo pone sobre negro si es transparente: va a sangre
    png(MARCA / 'icono.svg', WEB / 'apple-touch-icon.png', 180)
    # Maskable: el símbolo dentro del círculo de 80 % que Android deja visible
    escribir(temporal / 'mascara.svg', svg(fondo() + escala(simbolo(), round(0.4 * 1024 / LEJANO * 0.97, 3))))
    png(temporal / 'mascara.svg', WEB / 'icon-mask.png', 512)
    escribir(temporal / 'og.svg', vista_previa(1200, 630))
    png(temporal / 'og.svg', temporal / 'og.png', 1200, 630)
    magick(temporal / 'og.png', '-strip', WEB / 'og.png')
    escribir(
        WEB / 'manifest.webmanifest',
        json.dumps(
            {
                'id': '/',
                'name': f'{NOMBRE} · IT Delivery',
                'short_name': 'Asistente',
                'description': 'Preguntas en español o inglés con citas a la documentación.',
                'lang': 'es',
                'start_url': '/',
                'scope': '/',
                'display': 'standalone',
                'background_color': GRAFITO,
                'theme_color': GRAFITO,
                'icons': [
                    {'src': '/icon-192.png', 'type': 'image/png', 'sizes': '192x192'},
                    {'src': '/icon-512.png', 'type': 'image/png', 'sizes': '512x512'},
                    {'src': '/icon-mask.png', 'type': 'image/png', 'sizes': '512x512', 'purpose': 'maskable'},
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
        + '\n',
    )

    print('Celular')
    # iOS 26: la capa sin fondo para Icon Composer, y el ícono a sangre y sin transparencia para la tienda
    escribir(temporal / 'ios-capa.svg', svg(escala(simbolo(), 0.86)))
    png(temporal / 'ios-capa.svg', MOVIL / 'ios-capa.png', 1024)
    magick(
        MARCA / 'icono.png',
        '-background',
        GRAFITO,
        '-alpha',
        'remove',
        '-alpha',
        'off',
        f'PNG24:{MOVIL / "app-store.png"}',
    )
    # Android adaptativo, capas de 108 dp a 432 px: el símbolo cabe en el círculo seguro de 66 dp
    seguro = round(33 / 108 * 1024 / LEJANO * 0.97, 3)
    escribir(temporal / 'android-frente.svg', svg(escala(simbolo(), seguro)))
    escribir(temporal / 'android-monocromo.svg', svg(f'<g color="#fff">{escala(simbolo(tinta=True), seguro)}</g>'))
    escribir(temporal / 'android-fondo.svg', svg(fondo()))
    for capa in ('frente', 'monocromo', 'fondo'):
        png(temporal / f'android-{capa}.svg', MOVIL / f'android-{capa}.png', 432)
    png(temporal / 'mascara.svg', MOVIL / 'play-icono.png', 512)
    # Pantalla de carga de Android 12: el símbolo dentro del círculo de 192 de 288 dp
    escribir(temporal / 'splash.svg', svg(escala(simbolo(), round(1024 / 3 / LEJANO * 0.97, 3))))
    png(temporal / 'splash.svg', MOVIL / 'splash.png', 1152)
    escribir(temporal / 'play.svg', vista_previa(1024, 500))
    png(temporal / 'play.svg', MOVIL / 'play-destacada.png', 1024, 500)
    # Avatar para GitHub, GitLab y redes: lo recortan en círculo
    png(temporal / 'mascara.svg', MARCA / 'avatar.png', 512)

    shutil.rmtree(temporal)
    print('Listo. Revisar con una captura antes de commitear.')


if __name__ == '__main__':
    main()
