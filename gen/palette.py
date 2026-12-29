"""Paleta, nomes e utilitários. Todas as cores do tema saem daqui."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "theme"
SHOTS = ROOT / "screenshots"
VERSION = "1.0.0"
AUTHOR = "COS Retro 80"
LICENSE = "GPL-3.0-or-later"

NAME = "COS Retro 80"
SLUG = STYLE = SOUND = "cos-retro-80"
SCHEME = "COSRetro80"
WALL = ICONS = "COS-Retro-80"
CURSOR = "COS-Retro-80-cursors"
LNF = "org.cosretro80.desktop"
LIVE = "org.cosretro80.mesa"

C = dict(
    brand="#6bd968", on_brand="#07120a",    # o fósforo aceso: seleção, títulos, foco
    select="#28653a", on_select="#f2ffee",  # seleção nos programas: alguns mantêm o texto claro sobre ela
    focus="#2e7d42",                        # menu aberto e contorno de foco nos programas, também sob texto claro
    hot="#9bf08f", soft="#c9f7bd",          # mais claros, para texto em destaque
    dim="#2f6b3a", deep="#1a3822",          # fósforo quase apagado: contornos e janelas inativas
    text="#b9ecb0", muted="#7fb07c",
    view="#08110b", view_alt="#0b170f",
    window="#0c1710", window_alt="#112016", tooltip="#112016",
    button="#152a1b", button_alt="#1c3a25",
    # só estes fogem do verde, como as listras dos micros de 8 bits
    red="#ff7361", orange="#ff9d4d", yellow="#ffd35c", teal="#4fc4b8",
    ink="#050b07",
)
STRIPES = [C["red"], C["orange"], C["yellow"], C["brand"], C["teal"]]
ANSI = [C["button"], C["red"], C["brand"], C["yellow"], "#6fb1e0", "#e58fb0", C["teal"], C["text"]]
ANSI_HI = ["#5f8a62", "#ff9c8e", C["hot"], "#ffe394", "#9accf0", "#f5b3cb", "#86e3d8", "#eaffe4"]


def write(path, text):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def channels(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def rgb(color):
    return ",".join(map(str, channels(color)))


def ini(sections):
    return "\n".join(f"[{name}]\n" + "".join(f"{k}={v}\n" for k, v in values.items())
                     for name, values in sections.items())


def rasterize(svg, width=None, height=None):
    """SVG (texto) -> PNG (bytes)."""
    cmd = ["rsvg-convert", "--unlimited"]
    if width:
        cmd += ["-w", str(width)]
    if height:
        cmd += ["-h", str(height)]
    return subprocess.run(cmd, input=svg.encode(), check=True, stdout=subprocess.PIPE).stdout


def contrast(a, b):
    def lum(color):
        v = [x / 255 for x in channels(color)]
        v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def check():
    """Interrompe se algum texto ficar abaixo de 4.5:1 (WCAG AA)."""
    pairs = [(C["on_brand"], C["brand"]), (C["text"], C["deep"]), (C["on_select"], C["select"]), (C["on_select"], C["focus"]), (C["text"], C["select"])]
    for fg in ("text", "muted", "hot", "teal", "red", "orange", "yellow"):
        pairs += [(C[fg], C[bg]) for bg in ("window", "window_alt", "view", "button", "tooltip")]
    bad = [(a, b, round(contrast(a, b), 2)) for a, b in pairs if contrast(a, b) < 4.5]
    if bad:
        raise SystemExit(f"Contraste insuficiente: {bad}")
