"""Cursores em pixel art: desenhados em texto, gravados em Xcursor e no formato escalável do KWin."""
import json
import shutil
import struct
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from .palette import C, CURSOR, NAME, OUT, channels, ini, write
from .pixel import INKS, Px, grid

GRID = 16                              # a tela tem 16x16 pixels "de desenho"
SIZES = (24, 36, 48, 60, 72, 96)       # nominal; a imagem tem 4/3 disso, sempre múltiplo de 16
DELAY = 140
INK = dict(INKS, F=C["red"], S="#c4473a", K="#120504")   # F: cor do ponteiro, S: sua sombra

ARROW = """
    F........
    FF.......
    FFF......
    FFFF.....
    FFFFF....
    FFFFFF...
    FFFFFFF..
    FFFFFFFF.
    FFFFFSSSS
    FFSFF....
    FS.SFF...
    S...FF...
    ....SS..."""
HAND = """
    ..FF.......
    ..FF.......
    ..FF.......
    ..FFKFFKF..
    ..FFKFFKFKF
    F.FFKFFKFKF
    FFFFFFFFFFF
    FFFFFFFFFFF
    .FFFFFFFFFF
    .FFFFFFFFFS
    ..FFFFFFFFS
    ..FFFFFFFS.
    ...SSSSSS.."""
PALM = """
    ...F.F.....
    .F.F.F.F...
    .FKFKFKF...
    .FKFKFKF...
    .FKFKFKF.F.
    .FFFFFFFKF.
    FFFFFFFFFF.
    FFFFFFFFFF.
    .FFFFFFFFS.
    .FFFFFFFS..
    ..FFFFFFS..
    ...SSSSS..."""
FIST = """
    .FFKFFKFF..
    .FFKFFKFFF.
    FFFKFFKFFF.
    FFFFFFFFFF.
    FFFFFFFFFF.
    .FFFFFFFFS.
    .FFFFFFFS..
    ..FFFFFFS..
    ...SSSSS..."""
TEXT = """
    FF.FF
    ..F..
    ..F..
    ..F..
    ..F..
    ..F..
    ..F..
    ..F..
    ..F..
    ..F..
    ..F..
    FF.FF"""
EW = """
    ...F......F...
    ..FF......FF..
    .FFFFFFFFFFFF.
    FFFFFFFFFFFFFF
    .SFSSSSSSSSFS.
    ..SF......FS..
    ...S......S..."""
NWSE = """
    FFFFF......
    FFFF.......
    FFFF.......
    FFFFF......
    F..FFF.....
    ....FFF....
    .....FFF..F
    ......FFFFF
    .......FFFF
    .......FFFF
    ......FFFFF"""
MOVE = """
    ......FF......
    .....FFFF.....
    ....FFFFFF....
    ......FF......
    ..F...FF...F..
    .FF...FF...FF.
    FFFFFFFFFFFFFF
    FFFFFFFFFFFFFF
    .FF...FF...FF.
    ..F...FF...F..
    ......FF......
    ....FFFFFF....
    .....FFFF.....
    ......FF......"""
SPLIT = """
    .....F..F.....
    .....F..F.....
    ..F..F..F..F..
    .FF..F..F..FF.
    FFFFFF..FFFFFF
    FFFFFF..FFFFFF
    .FF..F..F..FF.
    ..F..F..F..F..
    .....F..F.....
    .....F..F....."""
EDGE = """
    FF......
    FF......
    FF..F...
    FF.FF...
    FFFFFFFF
    FFFFFFFF
    FF.FF...
    FF..F...
    FF......
    FF......"""
CORNER = """
    FFFFFFFF..
    FFFFFFFF..
    FF........
    FF.FFFF...
    FF.FFF....
    FF.FFFF...
    FF.F.FFF..
    FF....FFF.
    .......FFF
    ........FF"""
POINT = """
    ....FF....
    ...FFFF...
    ..FFFFFF..
    .FFFFFFFF.
    FFFFFFFFFF
    ...FFFF...
    ...FFFF...
    ...FFFF...
    ...FFFF...
    ...FFFF...
    ...SSSS..."""
CROSS = """
    ......F......
    ......F......
    ......F......
    ......F......
    .............
    .............
    FFFF..F..FFFF
    .............
    .............
    ......F......
    ......F......
    ......F......
    ......F......"""
CELL = """
    ...WWWW...
    ...WWWW...
    ...WWWW...
    WWWWWWWWWW
    WWWWWWWWWW
    WWWWWWWWWW
    WWWWWWWWWW
    ...WWWW...
    ...WWWW...
    ...WWWW..."""
BAN = """
    ...FFFFFF...
    ..FFFFFFFF..
    .FFF....FFF.
    FFF....FFFFF
    FF....FFF.FF
    FF...FFF..FF
    FF..FFF...FF
    FF.FFF....FF
    FFFFF....FFF
    .FFF....FFF.
    ..FFFFFFFF..
    ...FFFFFF..."""
LENS = """
    ..WWWWW.....
    .WDDDDDW....
    WDDDDDDDW...
    WDDDDDDDW...
    WDDDDDDDW...
    WDDDDDDDW...
    WDDDDDDDW...
    .WDDDDDW....
    ..WWWWWFF...
    .......FFF..
    ........FFF.
    .........FF."""
GLASS = ("""
    WWWWWWW
    .WYYYW.
    .WYYYW.
    ..WYW..
    ..W.W..
    .W...W.
    .W...W.
    WWWWWWW""", """
    WWWWWWW
    .W...W.
    .WYYYW.
    ..WYW..
    ..WYW..
    .W.Y.W.
    .W...W.
    WWWWWWW""", """
    WWWWWWW
    .W...W.
    .WY..W.
    ..WYW..
    ..WYW..
    .W.Y.W.
    .WYYYW.
    WWWWWWW""", """
    WWWWWWW
    .W...W.
    .W...W.
    ..W.W..
    ..WYW..
    .WYYYW.
    .WYYYW.
    WWWWWWW""", """
    W......W
    WWW..WWW
    WY.WW..W
    WYY..Y.W
    WYY..Y.W
    WY.WW..W
    WWW..WWW
    W......W""")
BADGES = {"copy": "..G..|..G..|GGGGG|..G..|..G..", "alias": ".TTTT|...TT|..T.T|.T..T|T....",
          "help": "YYYY.|...Y.|.YY..|.....|.Y...", "context-menu": "LLLLL|.....|LLLLL|.....|LLL.."}


def put(text, turn=0, flip=False, at=None):
    """Centraliza (ou posiciona em at) um desenho na tela e devolve (tela, canto)."""
    g = grid(text)
    if flip:
        g = g[:, ::-1]
    g = np.rot90(g, -turn)
    h, w = g.shape
    x, y = at or ((GRID - w) // 2, (GRID - h) // 2)
    return Px(GRID).stamp(x, y, g).outline()


def with_badge(name):
    return put(ARROW, at=(1, 1)).stamp(10, 10, Px(7).stamp(1, 1, BADGES[name].replace("|", "\n")).outline().a[:6, :6])


def sand(i, small=False):
    if not small:
        big = grid(GLASS[i]).repeat(1, 0)
        return Px(GRID).stamp((GRID - big.shape[1]) // 2, 4, big).outline()
    return put(ARROW, at=(1, 1)).stamp(8, 7, Px(9, 10).stamp(1, 1, GLASS[i]).outline().a[:9, :8])


def lens(sign):
    p = put(LENS, at=(1, 1)).rect(4, 5, 3, 1, "L")
    return p.rect(5, 4, 1, 3, "L") if sign == "+" else p


C8 = (8, 8)
# nome: (quadros, ponto ativo na grade de 16)
SHAPES = {
    "default": (put(ARROW, at=(1, 1)), (1, 1)), "right_ptr": (put(ARROW, flip=True, at=(6, 1)), (14, 1)),
    "pointer": (put(HAND, at=(2, 1)), (5, 1)), "openhand": (put(PALM), C8), "closedhand": (put(FIST), C8),
    "dnd-move": (put(FIST), C8), "text": (put(TEXT), C8), "vertical-text": (put(TEXT, 1), C8),
    "crosshair": (put(CROSS, at=(2, 2)), C8), "cell": (put(CELL), C8),
    "size_hor": (put(EW), C8), "size_ver": (put(EW, 1), C8), "size_fdiag": (put(NWSE), C8),
    "size_bdiag": (put(NWSE, 1), C8), "fleur": (put(MOVE), C8), "all-scroll": (put(MOVE), C8),
    "col-resize": (put(SPLIT), C8), "row-resize": (put(SPLIT, 1), C8),
    "left_side": (put(EDGE), (4, 8)), "top_side": (put(EDGE, 1), (8, 4)),
    "right_side": (put(EDGE, 2), (11, 8)), "bottom_side": (put(EDGE, 3), (8, 11)),
    "top_left_corner": (put(CORNER), (3, 3)), "top_right_corner": (put(CORNER, 1), (12, 3)),
    "bottom_right_corner": (put(CORNER, 2), (12, 12)), "bottom_left_corner": (put(CORNER, 3), (3, 12)),
    "up-arrow": (put(POINT), (8, 2)), "right-arrow": (put(POINT, 1), (13, 8)),
    "down-arrow": (put(POINT, 2), (8, 13)), "left-arrow": (put(POINT, 3), (2, 8)),
    "not-allowed": (put(BAN), C8), "no-drop": (put(BAN), C8), "dnd-no-drop": (put(BAN), C8),
    **{n: (with_badge(n), (1, 1)) for n in BADGES},
    "zoom-in": (lens("+"), (5, 5)), "zoom-out": (lens("-"), (5, 5)),
    "wait": ([sand(i) for i in range(5)], C8), "progress": ([sand(i, True) for i in range(5)], (1, 1)),
}
ALIASES = {
    "default": "arrow left_ptr top_left_arrow size-bdiag size-fdiag size-hor size-ver center_ptr",
    "progress": "half-busy left_ptr_watch 00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599",
    "wait": "watch", "pointer": "hand1 hand2 pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106",
    "text": "ibeam xterm", "crosshair": "cross tcross", "cell": "plus", "openhand": "grab", "closedhand": "grabbing",
    "dnd-move": "move dnd-none 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff",
    "copy": "dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8",
    "alias": "link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8",
    "help": "whats_this question_arrow left_ptr_help 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    "not-allowed": "circle crossed_circle 03b6e0fcb3499374a867c041f52298f0", "no-drop": "forbidden",
    "size_hor": "e-resize w-resize ew-resize h_double_arrow sb_h_double_arrow",
    "size_ver": "n-resize s-resize ns-resize v_double_arrow sb_v_double_arrow 00008160000006810000408080010102",
    "size_fdiag": "nw-resize se-resize nwse-resize", "size_bdiag": "ne-resize sw-resize nesw-resize",
    "fleur": "size_all", "col-resize": "split_h", "row-resize": "split_v",
}


def pixels(frame, k):
    """ARGB little-endian, como o Xcursor exige (só há pixels opacos ou vazios)."""
    out = np.zeros((GRID, GRID, 4), np.uint8)
    for letter in np.unique(frame.a):
        if letter != ".":
            r, g, b = channels(INK[letter])
            out[frame.a == letter] = (b, g, r, 255)
    return out.repeat(k, 0).repeat(k, 1).tobytes()


def xcursor(frames, hotspot):
    chunks, toc, pos = [], [], 16 + 12 * len(frames) * len(SIZES)
    for size in SIZES:
        px = size * 4 // 3
        k = px // GRID
        for frame in frames:
            hx, hy = (v * k for v in hotspot)
            chunk = struct.pack("<9I", 36, 0xfffd0002, size, 1, px, px, hx, hy, DELAY if len(frames) > 1 else 0) + pixels(frame, k)
            toc.append(struct.pack("<3I", 0xfffd0002, size, pos))
            chunks.append(chunk)
            pos += len(chunk)
    return b"Xcur" + struct.pack("<3I", 16, 0x10000, len(toc)) + b"".join(toc + chunks)


def build():
    root = OUT / "icons" / CURSOR
    shutil.rmtree(root, ignore_errors=True)
    (root / "cursors").mkdir(parents=True)

    def make(item):
        name, (frames, hotspot) = item
        frames = frames if isinstance(frames, list) else [frames]
        (root / "cursors" / name).write_bytes(xcursor(frames, hotspot))
        meta = []
        for i, frame in enumerate(frames):
            file = f"{name}.svg" if len(frames) == 1 else f"{name}-{i + 1:02}.svg"
            write(f"icons/{CURSOR}/cursors_scalable/{name}/{file}", frame.svg(32, INK))
            meta.append(dict(filename=file, hotspot_x=hotspot[0] * 2, hotspot_y=hotspot[1] * 2, nominal_size=24,
                             **({"delay": DELAY} if len(frames) > 1 else {})))
        write(f"icons/{CURSOR}/cursors_scalable/{name}/metadata.json", json.dumps(meta, indent=4) + "\n")

    with ThreadPoolExecutor() as pool:
        list(pool.map(make, SHAPES.items()))
    for target, names in ALIASES.items():
        for name in names.split():
            for folder in ("cursors", "cursors_scalable"):
                (root / folder / name).symlink_to(target)
    write(f"icons/{CURSOR}/index.theme", ini({"Icon Theme": dict(
        Name=f"{NAME} (cursor)", Comment="Pixel art coral, como os ponteiros de 16 bits", Inherits="breeze_cursors", Example="default")}))
