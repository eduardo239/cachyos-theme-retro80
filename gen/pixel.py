"""Kit de pixel art: tudo é desenhado numa grade e vira SVG de retângulos inteiros."""
import numpy as np

from .palette import C

INKS = {   # letras usadas nos desenhos
    "K": C["ink"], "D": C["deep"], "M": C["dim"], "G": C["brand"], "L": C["soft"],
    "R": C["red"], "O": C["orange"], "Y": C["yellow"], "T": C["teal"], "W": "#f2ffee",
}


def path(mask):
    """Máscara booleana -> atributo d, com pixels vizinhos unidos em blocos."""
    runs, out = {}, []
    for y, row in enumerate(np.vstack([mask, np.zeros((1, mask.shape[1]), bool)])):
        edges = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(np.int8), [0]])))
        now = {(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2])}
        for run in set(runs) - now:
            top = runs.pop(run)
            out.append((top, f"M{run[0]},{top}H{run[1]}V{y}H{run[0]}Z"))
        for run in now - set(runs):
            runs[run] = y
    return "".join(d for _, d in sorted(out))


def grid(text):
    """Desenho em texto -> matriz de letras ('.' é transparente)."""
    rows = [r.strip() for r in text.strip().splitlines()]
    width = max(map(len, rows))
    return np.array([list(r.ljust(width, ".")) for r in rows])


class Px:
    """Tela pequena com as operações de um editor de pixels."""

    def __init__(self, w, h=None):
        self.a = np.full((h or w, w), ".")

    def rect(self, x, y, w, h, ink):
        self.a[max(0, y):y + h, max(0, x):x + w] = ink
        return self

    def box(self, x, y, w, h, fill, edge="K", notch=0):
        """Retângulo com contorno de 1px e, se pedido, cantos recortados."""
        keep = self.a.copy()
        self.rect(x, y, w, h, edge).rect(x + 1, y + 1, w - 2, h - 2, fill)
        for i in range(notch):
            for cx, cy, sx, sy in ((x, y, 1, 1), (x + w - 1, y, -1, 1), (x, y + h - 1, 1, -1), (x + w - 1, y + h - 1, -1, -1)):
                for j in range(notch - i):
                    px, py = cx + sx * j, cy + sy * i
                    self.a[py, px] = keep[py, px]
                self.a[cy + sy * i, cx + sx * (notch - i)] = edge
        return self

    def line(self, x0, y0, x1, y1, ink):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.a[round(y0 + (y1 - y0) * i / n), round(x0 + (x1 - x0) * i / n)] = ink
        return self

    def disc(self, cx, cy, r, ink):
        y, x = np.ogrid[:self.a.shape[0], :self.a.shape[1]]
        self.a[(x - cx) ** 2 + (y - cy) ** 2 <= r * r] = ink
        return self

    def stamp(self, x, y, text, ink=None):
        """Carimba um desenho em texto; com ink, tudo que não é '.' usa essa cor."""
        g = grid(text) if isinstance(text, str) else text
        for j, i in zip(*np.nonzero(g != ".")):
            if 0 <= y + j < self.a.shape[0] and 0 <= x + i < self.a.shape[1]:
                self.a[y + j, x + i] = ink or g[j, i]
        return self

    def outline(self, ink="K", corners=True):
        solid = self.a != "."
        pad = np.pad(solid, 1)
        grown = np.zeros_like(solid)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if corners or not (dx and dy):
                    grown |= np.roll(pad, (dy, dx), (0, 1))[1:-1, 1:-1]
        self.a[grown & ~solid] = ink
        return self

    def body(self, inks=INKS):
        return "".join(f'<path fill="{inks[k]}" d="{path(self.a == k)}"/>' for k in np.unique(self.a) if k != ".")

    def svg(self, size=None, inks=INKS):
        h, w = self.a.shape
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size or w}" height="{(size or w) * h // w}" '
                f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges">{self.body(inks)}</svg>\n')
