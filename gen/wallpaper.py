"""Wallpaper: uma mesa de 1984 em pixel art, só com os tons do fósforo.

A cena é pintada numa tela de 640x300: um mapa de tons (o que cada coisa é) vezes um mapa de
luz (monitor e luminária), mais o que brilha sozinho. O resultado é pontilhado (Bayer) em poucos
verdes e ampliado sem suavizar. As listras são a única cor de fora.
"""
import json

import numpy as np
from PIL import Image, ImageDraw

from .palette import C, LIVE, NAME, OUT, STRIPES, VERSION, WALL, channels, write
from .pixel import grid

W, H, DESK = 640, 300, 226                     # DESK: linha do tampo da mesa
CX = 398                                       # centro do computador
# (tamanho final, recorte da cena, ampliação)
SIZES = (((3840, 2160), (80, 30, 560, 300), 8), ((5120, 2160), (0, 30, 640, 300), 8),
         ((3840, 2400), (80, 0, 560, 300), 8), ((2560, 1080), (0, 30, 640, 300), 4),
         ((1920, 1080), (80, 30, 560, 300), 4))
RAMP = ["#040906", "#08130c", "#0f2316", "#1b3f26", "#2f6b3a", "#4fa353", "#7fe078", "#cdf9c0"]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
SCREEN = (CX - 47, DESK - 124, 94, 66)         # x, y, largura, altura
CURSOR = (SCREEN[0] + 8, SCREEN[1] + 49, 4, 6)
LED = (CX + 57, DESK - 14, 3, 2)
MUG = (214, DESK - 3)

FONT = {k: v.split() for k, v in {   # 3x5, com algumas letras largas
    "C": "### #.. #.. #.. ###", "O": "### #.# #.# #.# ###", "S": "### #.. ### ..# ###", "R": "### #.# ##. #.# #.#",
    "E": "### #.. ##. #.. ###", "T": "### .#. .#. .#. .#.", "8": "### #.# ### #.# ###", "0": "### #.# #.# #.# ###",
    "6": "#.. #.. ### #.# ###", "4": "#.# #.# ### ..# ..#", "K": "#.# #.# ##. #.# #.#", "A": "### #.# ### #.# #.#",
    "M": "#...# ##.## #.#.# #...# #...#", "P": "### #.# ### #.. #..", "N": "#..# ##.# #.## #..# #..#", ".": ". . . . #",
    "V": "#.# #.# #.# #.# .#.", "I": "# # # # #", "D": "##. #.# #.# #.# ##.", "1": ".# ## .# .# .#", "9": "### #.# ### ..# ..#",
    " ": ".. .. .. .. .."}.items()}


class Scene:
    def __init__(self):
        self.tone = Image.new("F", (W, H), .5)      # quanto a superfície reflete
        self.glow = Image.new("F", (W, H), 0)       # luz própria
        self.tint = Image.new("L", (W, H), 0)       # 1..5: listra colorida
        self.t, self.g, self.c = (ImageDraw.Draw(i) for i in (self.tone, self.glow, self.tint))

    def rect(self, x, y, w, h, tone):
        self.t.rectangle((x, y, x + w - 1, y + h - 1), fill=tone)
        self.c.rectangle((x, y, x + w - 1, y + h - 1), fill=0)

    def poly(self, pts, tone):
        self.t.polygon(pts, fill=tone)
        self.c.polygon(pts, fill=0)

    def block(self, x, y, w, h, tone, light=.35, dark=.45):
        """Volume simples: topo e esquerda claros, direita e base escuras."""
        self.rect(x, y, w, h, tone)
        self.rect(x, y, w, 1, tone + light)
        self.rect(x, y, 1, h, tone + light * .5)
        self.rect(x + w - 1, y + 1, 1, h - 1, tone * dark)
        self.rect(x, y + h - 1, w, 1, tone * dark)

    def text(self, x, y, text, value, layer=None):
        for ch in text:
            g = FONT[ch]
            for j, row in enumerate(g):
                for i, on in enumerate(row):
                    if on == "#":
                        (layer or self.g).point((x + i, y + j), fill=value)
            x += len(g[0]) + 1

    def stripes(self, x, y, w, each, vertical=False):
        for i in range(5):
            box = (x + i * each, y, x + (i + 1) * each - 1, y + w - 1) if vertical else (x, y + i * each, x + w - 1, y + (i + 1) * each - 1)
            self.c.rectangle(box, fill=i + 1)

    # -- cenário
    def wall(self):
        rng = np.random.default_rng(80)
        base = np.full((H, W), .40)
        base[:, ::40] = .27                               # emendas do lambri
        base[:, 1::40] = .50
        base += rng.normal(0, .012, (H, W))
        self.tone.paste(Image.fromarray(base.astype(np.float32)))
        self.t, self.g, self.c = (ImageDraw.Draw(i) for i in (self.tone, self.glow, self.tint))
        # faixa pintada na parede: corre reta, desce em 45 graus e segue atrás do monitor
        each = 8
        for i in range(5):
            y0, y1, turn = 66 + i * each, 136 + i * each, 236 - i * each * .414
            drop = 70
            pts = [(0, y0), (turn, y0), (turn + drop, y1), (W, y1),
                   (W, y1 + each), (turn + drop - each * .414, y1 + each), (turn - each * .414, y0 + each), (0, y0 + each)]
            self.c.polygon(pts, fill=i + 1)

    def window(self):
        """Janela à esquerda, com persiana, lua e prédios."""
        x, y, w, h = 92, 112, 86, 78
        self.block(x - 5, y - 5, w + 10, h + 10, .62)
        self.rect(x, y, w, h, 0)
        self.g.rectangle((x, y, x + w - 1, y + h - 1), fill=.10)
        self.g.ellipse((x + 54, y + 12, x + 70, y + 28), fill=.80)
        self.g.ellipse((x + 50, y + 9, x + 65, y + 24), fill=.10)
        rng = np.random.default_rng(12)
        for sx, sy in zip(rng.integers(3, w - 3, 16), rng.integers(3, 40, 16)):
            self.g.point((x + int(sx), y + int(sy)), fill=.55)
        px = x
        for bw, bh in ((13, 24), (10, 36), (15, 18), (9, 30), (14, 41), (12, 22), (13, 32)):
            bw = min(bw, x + w - px)
            self.g.rectangle((px, y + h - bh, px + bw - 1, y + h - 1), fill=.02)
            for wy in range(y + h - bh + 3, y + h - 3, 4):
                for wx in range(px + 2, px + bw - 2, 3):
                    if rng.random() < .34:
                        self.g.point((wx, wy), fill=.62)
            px += bw
        self.rect(x + w // 2 - 1, y, 3, h, .55)
        self.g.rectangle((x + w // 2 - 1, y, x + w // 2 + 1, y + h - 1), fill=0)
        self.rect(x, y + h // 2, w, 3, .55)
        self.g.rectangle((x, y + h // 2, x + w - 1, y + h // 2 + 2), fill=0)
        self.block(x - 9, y + h + 5, w + 18, 5, .75)

    def shelf(self):
        """Prateleira à direita, com fitas e livros."""
        x, y = 492, 112
        self.block(x, y, 106, 5, .72)
        self.rect(x + 8, y + 5, 3, 7, .45)
        self.rect(x + 95, y + 5, 3, 7, .45)
        for i, (w, h, tone) in enumerate(((9, 34, .5), (7, 30, .8), (11, 36, .38), (8, 32, .65), (6, 28, .9), (10, 34, .45))):
            bx = x + 6 + sum(v[0] for v in ((9, 0), (7, 0), (11, 0), (8, 0), (6, 0), (10, 0))[:i])
            self.block(bx, y - h, w, h, tone)
            self.rect(bx + 2, y - h + 5, w - 4, 2, 1 if tone < .6 else .25)
            self.rect(bx + 2, y - 7, w - 4, 1, 1 if tone < .6 else .25)
        for i in range(4):                                # caixinhas de fita deitadas
            self.block(x + 64 + (i % 2) * 2, y - 7 * (i + 1), 34, 7, .5 + .12 * (i % 3))
            self.rect(x + 69 + (i % 2) * 2, y - 7 * (i + 1) + 2, 20, 3, .95)

    def desk(self):
        self.rect(0, DESK, W, H - DESK, .52)
        self.rect(0, DESK, W, 1, .95)
        for i, y in enumerate((DESK + 12, DESK + 27, DESK + 47)):   # veios da madeira
            for x in range(-30 * i, W, 97):
                self.rect(x, y, 58, 1, .40)
                self.rect(x + 40, y + 5, 45, 1, .42)

    def shadow(self, x, y, w, h=4):
        self.rect(x, y, w, h, .14)

    def computer(self):
        x, y = CX - 66, DESK - 18
        self.shadow(x - 3, DESK + 7, 142, 4)
        # gabinete com dois drives
        self.block(x, y, 132, 25, .74)
        self.rect(x + 1, y + 21, 130, 1, .5)
        for i in range(12):
            self.rect(x + 7 + i * 3, y + 7, 1, 9, .30)
        for dx in (50, 86):
            self.block(x + dx, y + 4, 33, 14, .34)
            self.rect(x + dx + 4, y + 10, 25, 2, .06)
            self.rect(x + dx + 13, y + 8, 7, 5, .55)
        # pescoço e monitor
        self.rect(CX - 26, y - 6, 52, 6, .30)
        mx, my, mw, mh = CX - 62, y - 118, 124, 112
        self.block(mx, my, mw, mh, .78)
        self.rect(mx + 3, my + 3, mw - 6, 1, .95)
        sx, sy, sw, sh = SCREEN
        self.rect(sx - 7, sy - 7, sw + 14, sh + 14, .42)
        self.rect(sx - 7, sy - 7, sw + 14, 2, .22)
        self.rect(sx - 7, sy - 7, 2, sh + 14, .26)
        self.rect(sx - 4, sy - 4, sw + 8, sh + 8, .05)
        # tela com cantos curvos
        yy, xx = np.mgrid[0:sh, 0:sw]
        u, v = (xx - sw / 2 + .5) / (sw / 2), (yy - sh / 2 + .5) / (sh / 2)
        inside = np.abs(u) ** 7 + np.abs(v) ** 7 < 1
        lit = .235 - .10 * (u ** 2 + v ** 2) - .035 * (yy % 2)
        glow = np.array(self.glow)
        glow[sy:sy + sh, sx:sx + sw] = np.where(inside, lit, glow[sy:sy + sh, sx:sx + sw])
        self.glow.paste(Image.fromarray(glow.astype(np.float32)))
        self.g = ImageDraw.Draw(self.glow)
        self.text(sx + 8, sy + 8, "COS RETRO 80 V1.0", .97)
        self.g.rectangle((sx + 8, sy + 16, sx + sw - 9, sy + 16), fill=.5)
        for i, line in enumerate(("64K RAM OK", "DISCO A. OK", "SOM OK")):
            self.text(sx + 8, sy + 21 + i * 7, line, .74)
        self.text(sx + 8, sy + 42, "PRONTO.", .97)
        # painel do monitor: selo listrado e botões
        self.stripes(mx + 8, my + mh - 12, 18, 1)
        for i in range(3):
            self.rect(mx + mw - 28 + i * 8, my + mh - 11, 5, 4, .35)
            self.rect(mx + mw - 28 + i * 8, my + mh - 11, 5, 1, .95)
        # teclado
        kx, ky, kw = CX - 62, DESK + 20, 116
        self.shadow(kx - 6, ky + 25, kw + 14, 4)
        self.poly([(kx + 4, ky), (kx + kw - 4, ky), (kx + kw, ky + 21), (kx, ky + 21)], .74)
        self.rect(kx + 4, ky, kw - 8, 1, 1)
        self.block(kx - 1, ky + 21, kw + 2, 5, .55)
        for r in range(4):
            off, n = (0, 2, 4, 1)[r], (15, 15, 14, 15)[r]
            for i in range(n):
                self.rect(kx + 8 + off // 2 + i * 6, ky + 3 + r * 4, 5, 3, .26)
                self.rect(kx + 8 + off // 2 + i * 6, ky + 3 + r * 4, 4, 1, .52)
            self.rect(kx + 101, ky + 3 + r * 4, 8, 3, .30)
        self.rect(kx + 28, ky + 19, 46, 2, .32)
        self.stripes(kx + 88, ky + 22, 3, 3, vertical=True)

    def lamp(self):
        x = 288
        self.shadow(x - 16, DESK + 8, 40)
        self.block(x - 14, DESK + 2, 32, 7, .62)
        for a, b in (((x, DESK + 2), (x - 13, DESK - 40)), ((x - 13, DESK - 40), (x + 6, DESK - 82))):
            for d in range(3):
                self.t.line((a[0] + d, a[1], b[0] + d, b[1]), fill=(.95, .6, .3)[d])
                self.c.line((a[0] + d, a[1], b[0] + d, b[1]), fill=0)
        self.rect(x - 15, DESK - 43, 7, 6, .9)
        self.poly([(x + 3, DESK - 92), (x + 12, DESK - 92), (x + 25, DESK - 72), (x - 13, DESK - 72)], .62)
        self.poly([(x + 3, DESK - 92), (x + 6, DESK - 92), (x - 6, DESK - 72), (x - 13, DESK - 72)], .95)
        self.g.rectangle((x - 9, DESK - 71, x + 21, DESK - 70), fill=1)

    def mug(self):
        x, y = MUG
        self.shadow(x - 2, y + 25, 34)
        for d in range(3):
            self.t.rectangle((x + 22 + d, y + 5 + d, x + 31 - d, y + 17 - d), outline=.7 if d < 2 else .2)
        self.block(x, y, 25, 27, .70)
        self.rect(x + 1, y + 1, 23, 3, .12)
        self.stripes(x, y + 9, 25, 2)

    def cassette(self):
        x, y = 60, DESK + 24
        self.shadow(x + 2, y + 32, 62)
        self.block(x, y, 60, 33, .46)
        self.block(x + 4, y + 3, 52, 20, .88)
        self.rect(x + 8, y + 6, 40, 1, .3)
        self.stripes(x + 5, y + 8, 50, 1)
        self.rect(x + 12, y + 13, 36, 8, .2)
        for cx in (x + 18, x + 41):
            self.t.ellipse((cx - 3, y + 14, cx + 3, y + 20), fill=.95)
            self.rect(cx - 1, y + 16, 2, 2, .1)
        self.poly([(x + 11, y + 32), (x + 14, y + 26), (x + 46, y + 26), (x + 49, y + 32)], .62)

    def floppy(self, x, y, stripe=True):
        self.shadow(x + 2, y + 41, 42, 3)
        self.block(x, y, 42, 42, .30, light=.5)
        self.rect(x + 11, y + 1, 22, 13, .80)
        self.rect(x + 24, y + 3, 5, 9, .18)
        self.rect(x + 5, y + 20, 32, 21, .92)
        self.rect(x + 8, y + 24, 26, 1, .35)
        self.rect(x + 8, y + 28, 18, 1, .35)
        if stripe:
            self.stripes(x + 5, y + 33, 32, 1)

    def joystick(self):
        x, y = 548, DESK + 8
        self.shadow(x - 2, y + 35, 56)
        self.poly([(x + 5, y + 12), (x + 45, y + 12), (x + 51, y + 34), (x - 1, y + 34)], .36)
        self.rect(x + 5, y + 12, 40, 1, .95)
        self.rect(x - 1, y + 31, 53, 4, .22)
        self.t.ellipse((x + 15, y + 12, x + 35, y + 22), fill=.16)
        self.rect(x + 22, y - 16, 6, 33, .40)
        self.rect(x + 23, y - 16, 1, 32, .95)
        self.t.ellipse((x + 18, y - 26, x + 31, y - 13), fill=.45)
        self.t.ellipse((x + 20, y - 24, x + 24, y - 20), fill=1)
        self.c.ellipse((x + 6, y + 15, x + 13, y + 20), fill=1)

    # -- luz e pontilhado
    def light(self):
        y, x = np.mgrid[0:H, 0:W].astype(float)
        sx, sy = SCREEN[0] + SCREEN[2] / 2, SCREEN[1] + SCREEN[3] / 2
        screen = 1.05 * np.exp(-(((x - sx) / 150) ** 2 + ((y - sy - 14) / 92) ** 2))
        lx, ly = 294, DESK - 72                     # cone da luminária
        below = np.clip((y - ly) / (DESK - ly), 0, None)
        cone = np.exp(-((x - lx) / (18 + 62 * np.minimum(below, 1.5))) ** 4) * (below > 0) * 1.15 / (1 + .5 * below)
        moon = .10 * np.exp(-(((x - 135) / 90) ** 2 + ((y - 150) / 70) ** 2))
        vignette = 1 - .35 * ((x / W - .5) * 2) ** 2
        desk = .20 * np.clip((y - DESK + 34) / 30, 0, 1)      # os objetos das pontas precisam aparecer
        return (.15 + desk + screen * (1 - desk) + cone * .8 + moon) * vignette

    def render(self):
        for part in (self.wall, self.window, self.shelf, self.desk, self.computer, self.lamp, self.mug, self.cassette):
            part()
        self.floppy(492, DESK + 12)
        self.joystick()
        light = self.light()
        value = np.clip(np.array(self.tone) * light + np.array(self.glow), 0, 1) ** .92
        bayer = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
        steps = len(RAMP) - 1
        index = np.clip(np.floor(value * steps + bayer), 0, steps).astype(int)
        image = np.array([channels(c) for c in RAMP], np.uint8)[index]
        tint, shades = np.array(self.tint), np.array([.20, .34, .52, .74, 1.0])
        level = np.clip(np.floor(np.clip(light * .95, 0, 1) * 4 + bayer), 0, 4).astype(int)
        for i, color in enumerate(STRIPES, 1):
            m = tint == i
            image[m] = (np.array(channels(color))[None] * shades[level[m]][:, None]).astype(np.uint8)
        return image


STEAM = ("..#...|...#..|..##..|.##...|.#....|..#...", ".#....|..#...|...#..|..##..|.##...|..#...", "...#..|..##..|.##...|.#....|..#...|...#..")


def save(image, file):
    file = OUT / file
    file.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).quantize(256, dither=Image.Dither.NONE).save(file, optimize=True)


def build():
    base = f"wallpapers/{WALL}"
    write(f"{base}/metadata.json", json.dumps({"KPlugin": {
        "Id": WALL, "Name": f"{NAME} — Mesa de 1984", "License": "CC-BY-SA-4.0",
        "Authors": [{"Name": NAME}]}}, indent=4, ensure_ascii=False) + "\n")
    art = Scene().render()
    still = art.copy()
    x, y, w, h = CURSOR
    still[y:y + h, x:x + w] = channels(RAMP[-1])
    x, y, w, h = LED
    still[y:y + h, x:x + w] = channels(C["red"])
    for (w, h), (x0, y0, x1, y1), k in SIZES:
        save(still[y0:y1, x0:x1].repeat(k, 0).repeat(k, 1), f"{base}/contents/images/{w}x{h}.png")
    save(still[30:300, 80:560], f"{base}/contents/screenshot.png")
    # versão animada: a cena pequena e os quadros do vapor
    live = f"plasma/wallpapers/{LIVE}/contents/images"
    save(art, f"{live}/mesa.png")
    color = (*channels(RAMP[4]), 255)
    for i, frame in enumerate(STEAM):
        g = grid(frame.replace("|", "\n")).repeat(2, 0) == "#"
        rgba = np.zeros((*g.shape, 4), np.uint8)
        rgba[g] = color
        Image.fromarray(rgba).save(OUT / live / f"vapor-{i}.png")
