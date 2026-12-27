#!/usr/bin/env python3
"""Draws the Porchboard logo in every form the app needs, into files/.

    python3 build-icons.py PlusJakartaSans[wght].ttf

Only needed after changing the drawing; the results are committed. Needs
rsvg-convert, ImageMagick and fonttools. The font is on Google Fonts (OFL); the
lettering is outlined, so nothing else needs it.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FILES = Path(__file__).resolve().parent / "files"
PUBLIC = FILES / "frontend/public"
STARTER = FILES / "backend/internal/brand/starter"

INK, PAPER, AMBER = "#0F172A", "#F8FAFC", "#FBBF24"
STOPS = ('<stop offset="0" stop-color="#0B2A45"/><stop offset=".5" stop-color="#0369A1"/>'
         '<stop offset="1" stop-color="#5661DB"/>')
GRADIENT = f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">{STOPS}</linearGradient></defs>'

# A photo board under a porch roof, on a 96 x 96 grid. The house is the one of
# the Porchlight mark. frontend/src/components/ui/Logo.tsx has the same drawing.
HOUSE = ('<path d="M14 43.5 42.7 17.6a8 8 0 0 1 10.6 0L82 43.5V74a8 8 0 0 1-8 8H22a8 8 0 0 1-8-8Z" '
         'fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="round"/>')
BOARD = ('<rect class="a" x="27" y="43" width="19" height="27" rx="3" fill="{c}"/>'
         '<rect class="b" x="51" y="43" width="18" height="11" rx="3" fill="{pin}"/>'
         '<rect class="c" x="51" y="59" width="18" height="11" rx="3" fill="{c}"/>')


def mark(color, pin=AMBER):
    return (HOUSE + BOARD).format(c=color, pin=pin)


def svg(box, body, extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}"{extra}>{body}</svg>\n'


def tile(radius, scale):
    """The mark on the gradient; scale is the share of the edge the mark takes."""
    s = 512 * scale / 96
    x, y = 256 - 48 * s, 256 - 48.8 * s  # the drawing's middle is (48, 48.8)
    return svg("0 0 512 512", f'{GRADIENT}<rect width="512" height="512" rx="{radius}" fill="url(#g)"/>'
               f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.4f})">{mark(PAPER)}</g>')


def wordmark(font_file):
    """'Porchboard' as one path, 48 units high per em, and its width."""
    font = instantiateVariableFont(TTFont(font_file), {"wght": 800})
    glyphs, names, scale = font.getGlyphSet(), font.getBestCmap(), 48 / font["head"].unitsPerEm
    outline, x = SVGPathPen(glyphs, ntos=lambda n: f"{n:.2f}".rstrip("0").rstrip(".")), 0.0
    for char in "Porchboard":
        glyph = glyphs[names[ord(char)]]
        # Font units point up, SVG units point down.
        glyph.draw(TransformPen(outline, (scale, 0, 0, -scale, x, 0)))
        x += (glyph.width - 0.005 * font["head"].unitsPerEm) * scale
    return f'<path d="{outline.getCommands()}"/>', x


def png(source, out, width):
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rsvg-convert", "-w", str(width), "-o", str(out)], input=source.encode(), check=True)


def text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rounded, small, full, maskable = tile(112, .74), tile(96, .86), tile(0, .70), tile(0, .56)

    text(PUBLIC / "favicon.svg", small)
    png(small, PUBLIC / "favicon-16.png", 16)
    png(small, PUBLIC / "favicon-32.png", 32)
    with tempfile.TemporaryDirectory() as tmp:
        sizes = [Path(tmp, f"{n}.png") for n in (16, 32, 48)]
        for file in sizes:
            png(small, file, int(file.stem))
        subprocess.run(["magick", *map(str, sizes), str(PUBLIC / "favicon.ico")], check=True)
    png(rounded, PUBLIC / "icon-192.png", 192)
    png(rounded, PUBLIC / "icon-512.png", 512)
    png(maskable, PUBLIC / "icon-maskable-192.png", 192)
    png(maskable, PUBLIC / "icon-maskable-512.png", 512)
    png(full, PUBLIC / "apple-touch-icon.png", 180)
    # Android uses only the transparency of a notification badge.
    png(svg("8 8 80 80", mark("#fff", "#fff")), PUBLIC / "badge-72.png", 72)

    # The pictures go up on the board one after the other.
    style = ("<style>.a,.b,.c{transform-box:fill-box;transform-origin:center;"
             "animation:pin 2.4s cubic-bezier(.22,1,.36,1) infinite}.b{animation-delay:.25s}.c{animation-delay:.5s}"
             "@keyframes pin{0%{opacity:0;transform:scale(.4)}20%,75%{opacity:1;transform:none}"
             "95%,100%{opacity:0;transform:scale(.4)}}"
             "@media (prefers-reduced-motion:reduce){.a,.b,.c{animation:none}}</style>")
    text(PUBLIC / "brand/porchboard-loader.svg", svg("0 0 96 96", style + mark("#0369A1")))

    letters, width = wordmark(sys.argv[1])

    def lockup(color, lettering):
        return svg(f"8 11 {width + 92:.1f} 76", f'{GRADIENT}{mark(color)}'
                   f'<g fill="{lettering}" transform="translate(98 66)">{letters}</g>')

    sweep = lockup("#0369A1", "url(#w)").replace(
        "</defs>", f'<linearGradient id="w" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{width:.0f}" y2="0">'
        f"{STOPS}</linearGradient></defs>")
    for name, source, pixels in [
        ("logo-ink", lockup(INK, INK), 2048), ("logo-paper", lockup(PAPER, PAPER), 2048),
        ("logo-color", sweep, 2048), ("mark-ink", svg("0 0 96 96", mark(INK)), 1024),
        ("mark-paper", svg("0 0 96 96", mark(PAPER)), 1024), ("tile", rounded, 1024),
    ]:
        # Upstream's file names: its brand kit and tests refer to them.
        png(source, STARTER / f"hycanvas-{name}.png", pixels)


main()
