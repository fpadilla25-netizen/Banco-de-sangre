"""Código de barras Code 128 (juego B) como SVG, sin dependencias. Para etiquetas de bolsas y tubos."""
from django.utils.html import escape

# Anchos de barra/espacio de cada símbolo 0..106 (106 = STOP con barra final).
_PATRONES = (
    "212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 221312 231212 112232 122132 122231 113222 "
    "123122 123221 223211 221132 221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 212123 212321 "
    "232121 111323 131123 131321 112313 132113 132311 211313 231113 231311 112133 112331 132131 113123 113321 133121 "
    "313121 211331 231131 213113 213311 213131 311123 311321 331121 312113 312311 332111 314111 221411 431111 111224 "
    "111422 121124 121421 141122 141221 112214 112412 122114 122411 142112 142211 241211 221114 413111 241112 134111 "
    "111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 214121 412121 111143 111341 131141 114113 "
    "114311 411113 411311 113141 114131 311141 411131 211412 211214 211232 2331112"
).split()
_INICIO_B, _STOP = 104, 106


def code128_svg(texto, alto=40, modulo=2):
    texto = "".join(c for c in str(texto) if 32 <= ord(c) <= 126)
    valores = [ord(c) - 32 for c in texto]
    control = (_INICIO_B + sum((i + 1) * v for i, v in enumerate(valores))) % 103
    barras, x = [], 10 * modulo  # zona de silencio
    for simbolo in [_INICIO_B, *valores, control, _STOP]:
        for i, ancho in enumerate(_PATRONES[simbolo]):
            w = int(ancho) * modulo
            if i % 2 == 0:
                barras.append(f'<rect x="{x}" y="0" width="{w}" height="{alto}"/>')
            x += w
    ancho_total = x + 10 * modulo
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="barras" viewBox="0 0 {ancho_total} {alto}" '
            f'preserveAspectRatio="none" role="img" aria-label="Código de barras {escape(texto)}">{"".join(barras)}</svg>')
