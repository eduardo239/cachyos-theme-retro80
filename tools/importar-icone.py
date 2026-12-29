#!/usr/bin/env python3
"""Converte uma imagem de pixel art com fundo magenta ou transparente em ícone do tema.

Uso: tools/importar-icone.py imagem.png nome-do-icone [grade]
A grade é o número de pixels "de desenho" por lado da imagem (padrão: 48).
Grava gen/arte/<nome>.txt; depois rode python3 build.py icons e ./install.sh.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gen.palette import channels
from gen.pixel import INKS

if len(sys.argv) not in (3, 4):
    sys.exit(__doc__)
source, name, size = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) == 4 else 48
picture = Image.open(source).convert("RGBA")
clear = picture.getextrema()[3][0] == 0        # já tem transparência: o enquadramento é mantido
back = Image.new("RGBA", picture.size, "#ff00ff")
image = np.asarray(Image.alpha_composite(back, picture).convert("RGB"), float)
letters = [".", *INKS]
colors = np.array([(255, 0, 255), *map(channels, INKS.values())], float)
edges = lambda length: np.linspace(0, length, size + 1)
ys, xs = edges(image.shape[0]), edges(image.shape[1])
cells = np.full((size, size), ".")
for j in range(size):
    for i in range(size):
        # só o miolo de cada bloco: as bordas vêm borradas
        dy, dx = (ys[j + 1] - ys[j]) * .3, (xs[i + 1] - xs[i]) * .3
        y, x = round(ys[j] + dy), round(xs[i] + dx)
        block = image[y:max(y + 1, round(ys[j + 1] - dy)), x:max(x + 1, round(xs[i + 1] - dx))]
        cells[j, i] = letters[np.argmin(((colors - np.median(block, (0, 1))) ** 2).sum(1))]
# recorta e centraliza num quadrado com 1 pixel de folga
if clear:
    full, side = cells, size
else:
    rows, cols = np.nonzero((cells != ".").any(1))[0], np.nonzero((cells != ".").any(0))[0]
    art = cells[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    side = max(art.shape) + 2
    top, left = (side - art.shape[0]) // 2, (side - art.shape[1]) // 2
    full = np.full((side, side), ".")
    full[top:top + art.shape[0], left:left + art.shape[1]] = art
target = Path(__file__).resolve().parent.parent / "gen/arte" / f"{name}.txt"
target.parent.mkdir(exist_ok=True)
target.write_text("\n".join("".join(r) for r in full) + "\n")
print(f"{target} ({side}x{side})")
