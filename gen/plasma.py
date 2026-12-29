"""Cores, estilo Plasma, bordas de janela, splash e tema global."""
import json
import shutil

import numpy as np

from .palette import (AUTHOR, C, CURSOR, ICONS, LICENSE, LNF, NAME, OUT, ROOT, SCHEME, SHOTS, SLUG, STRIPES,
                      STYLE, VERSION, WALL, ini, rgb, write)
from .pixel import grid, path


# ------------------------------------------------------------ esquema de cores
def color_scheme():
    def group(bg, alt, **over):
        colors = dict(BackgroundAlternate=alt, BackgroundNormal=bg,
                      DecorationFocus=C["brand"], DecorationHover=C["hot"],
                      ForegroundActive=C["hot"], ForegroundInactive=C["muted"], ForegroundLink=C["teal"],
                      ForegroundNegative=C["red"], ForegroundNeutral=C["orange"], ForegroundNormal=C["text"],
                      ForegroundPositive=C["brand"], ForegroundVisited=C["yellow"])
        colors.update(over)
        return {k: rgb(v) for k, v in colors.items()}

    def selection(bg, alt, ink):
        return group(bg, alt, **{f"Foreground{n}": ink for n in ("Active", "Inactive", "Link", "Negative", "Neutral",
                                                               "Normal", "Positive", "Visited")})
    window = group(C["window"], C["window_alt"])
    zero = dict(ColorAmount=0, ColorEffect=0, IntensityAmount=0, IntensityEffect=0)
    colors = {
        "ColorEffects:Disabled": dict(zero, Color=rgb(C["window"]), ContrastAmount=0.6, ContrastEffect=1),
        "ColorEffects:Inactive": dict(zero, Color=rgb(C["muted"]), ContrastAmount=0, ContrastEffect=0,
                                      ChangeSelectionColor="false", Enable="false"),
        "Colors:Button": group(C["button"], C["button_alt"]),
        "Colors:Complementary": window, "Colors:Header": window, "Colors:Header][Inactive": window,
        "Colors:Selection": selection(C["select"], C["deep"], C["on_select"]),
        "Colors:Tooltip": group(C["tooltip"], C["window_alt"]),
        "Colors:View": group(C["view"], C["view_alt"]),
        "Colors:Window": window,
        "General": dict(ColorScheme=SCHEME, Name=NAME, shadeSortColumn="true"),
        "KDE": dict(contrast=4),
        "WM": dict(activeBackground=rgb(C["brand"]), activeBlend=rgb(C["on_brand"]), activeForeground=rgb(C["on_brand"]),
                   inactiveBackground=rgb(C["deep"]), inactiveBlend=rgb(C["text"]), inactiveForeground=rgb(C["text"]))}
    # o Breeze pinta o fundo da barra de menus com as cores de foco e de ponteiro, e o texto com a de seleção
    apps = {name: dict(values, DecorationFocus=rgb(C["focus"]), DecorationHover=rgb(C["select"])) if name.startswith("Colors:") else values
            for name, values in colors.items()}
    write(f"color-schemes/{SCHEME}.colors", ini(apps))
    # no Plasma o destaque é o fósforo aceso, usado nas bordas e nos medidores
    colors["Colors:Selection"] = selection(C["brand"], C["hot"], C["on_brand"])
    write(f"plasma/desktoptheme/{STYLE}/colors", ini(colors))


# --------------------------------------------------------------- kit de SVG
# Cada quadro é desenhado inteiro numa grade de pixels e depois fatiado em 9 partes.
MID = 24
SIDES = ("top", "right", "bottom", "left")


class Svg:
    def __init__(self):
        self.items, self.y = [], 0

    def add(self, xml, height):
        self.items.append(f'<g transform="translate(0,{self.y})">{xml}</g>')
        self.y += height + 4

    def hint(self, name, w, h):
        self.add(f'<rect id="{name}" width="{w}" height="{h}" fill="#f0f"/>', max(h, 1))

    def save(self, file):
        # as classes ColorScheme-* deixam o Plasma recolorir o SVG com o esquema ativo
        style = "".join(f".ColorScheme-{n}{{color:{C[c]};stop-color:{C[c]}}}" for n, c in {
            "Text": "text", "Background": "window", "ViewBackground": "view", "Highlight": "brand",
            "ButtonBackground": "button", "NeutralText": "orange", "PositiveText": "brand"}.items())
        write(file, f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="{self.y}" '
                    f'viewBox="0 0 200 {self.y}" shape-rendering="crispEdges"><defs><style type="text/css" '
                    f'id="current-color-scheme">{style}</style></defs>\n' + "\n".join(self.items) + "\n</svg>\n")


def paint(color, alpha):
    if color.startswith("#"):
        return f'fill="{color}" fill-opacity="{alpha}"'
    return f'class="ColorScheme-{color}" fill="currentColor" fill-opacity="{alpha}"'


def plate(size, inset=0, steps=0, step=2, corners="tl tr br bl"):
    """Placa retangular com cantos em escada. size = lado ou (largura, altura)."""
    w, h = size if isinstance(size, tuple) else (size, size)
    m = np.zeros((h, w), bool)
    m[inset:h - inset, inset:w - inset] = True
    for i in range(steps):
        a, b = step * i, step * (steps - i)      # linhas a..a+step perdem b pixels
        rows, cols = slice(inset + a, inset + a + step), slice(inset, inset + b)
        for name, view in (("tl", m), ("tr", m[:, ::-1]), ("br", m[::-1, ::-1]), ("bl", m[::-1])):
            if name in corners:
                view[rows, cols] = False
    return m


def slices(svg, prefix, layers, left, top, right=None, bottom=None, center=True):
    """layers = [(máscara, (cor, opacidade))]; as máscaras têm left+MID+right por top+MID+bottom."""
    right, bottom = right or left, bottom or top
    xs = dict(left=(0, left), mid=(left, left + MID), right=(left + MID, left + MID + right))
    ys = dict(top=(0, top), mid=(top, top + MID), bottom=(top + MID, top + MID + bottom))
    for row, (y0, y1) in ys.items():
        for col, (x0, x1) in xs.items():
            name = {("mid", "mid"): "center"}.get((row, col), (row if row != "mid" else "") + (col if col != "mid" else ""))
            if name == "center" and not center:
                continue
            w, h = x1 - x0, y1 - y0
            body = f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'
            for mask, ink in layers:
                part = mask[y0:y1, x0:x1]
                if part.any() and ink[1]:
                    body += f'<path {paint(*ink)} d="{path(part)}"/>'
            svg.add(f'<g id="{prefix}{name}">{body}</g>', h)


def margins(svg, prefix, value, side=None):
    for name in SIDES:
        v = side if side is not None and name in ("left", "right") else value
        svg.hint(f"{prefix}hint-{name}-margin", v, v)


def scanlines(size, period=3):
    m = np.zeros((size, size), bool)
    m[period - 1::period] = True
    return m


# -------------------------------------------------------------- estilo Plasma
def surface(file, alpha, margin, drop, border=1.0, panel=False, steps=2):
    """Janela do sistema: linha dupla, cantos em escada, scanlines e sombra dura."""
    svg, s = Svg(), 12
    n = 2 * s + MID
    shape, inner = plate(n, 0, steps), plate(n, 3, steps)
    layers = [(shape, ("Background", alpha)), (shape & scanlines(n), ("#000000", .16)),
              (shape & ~plate(n, 1, steps), ("Highlight", border)), (inner & ~plate(n, 4, steps), ("Highlight", .22 * border))]
    slices(svg, "", layers, s, s)
    slices(svg, "mask-", [(shape, ("Text", 1))], s, s)
    margins(svg, "", margin)
    svg.hint("hint-tile-center", 4, 4)
    if panel:
        margins(svg, "thick-", 8)
        svg.add(f'<rect id="thick-center" {paint("Background", alpha)} width="{MID}" height="{MID}"/>', MID)
    # sombra: a própria silhueta deslocada para baixo e para a direita, sem desfoque
    big = np.pad(shape, drop)
    cast = np.roll(big, (drop, drop), (0, 1)) & ~big
    slices(svg, "shadow-", [(cast, ("#000000", .5))], s + drop, s + drop, center=False)
    svg.add(f'<rect id="shadow-center" width="{MID}" height="{MID}" fill="#000" fill-opacity="0.001"/>', MID)
    # as laterais do Plasma têm só a largura da sombra, sem a parte que fica sob a janela
    for name, box in dict(top=(MID, drop, 0), left=(drop, MID, 0), right=(drop, MID, .5), bottom=(MID, drop, .5)).items():
        svg.items = [i for i in svg.items if f'id="shadow-{name}"' not in i]
        svg.add(f'<rect id="shadow-{name}" width="{box[0]}" height="{box[1]}" fill="#000" fill-opacity="{box[2]}"/>', box[1])
    for name in SIDES:
        svg.hint(f"shadow-hint-{name}-margin", drop, drop)
        svg.hint(f"shadow-hint-{name}-inset", drop, drop)
    svg.save(file)


def states(file, table, margin, side=None, gap=0, extra=None, s=6, steps=1):
    """Um SVG com vários estados: {prefixo: (fundo, borda)}."""
    svg = Svg()
    n = 2 * s + MID
    shape = plate(n, gap, steps)
    for prefix, (fill, border) in table.items():
        layers = [(shape, fill)]
        if border:
            layers.append((shape & ~plate(n, gap + 1, steps), border))
        slices(svg, f"{prefix}-", layers, s, s)
        margins(svg, f"{prefix}-", margin, side)
    svg.hint("hint-stretch-borders", 4, 4)
    if extra:
        extra(svg)
    svg.save(file)


def plasma_style():
    base = f"plasma/desktoptheme/{STYLE}"
    write(f"{base}/metadata.json", json.dumps({
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {"Id": STYLE, "Name": NAME, "Version": VERSION, "License": LICENSE,
                    "Description": "Linha dupla, cantos em pixel e scanlines", "Authors": [{"Name": AUTHOR}],
                    "EnabledByDefault": True},
        "X-Plasma-API": "5.0"}, indent=4, ensure_ascii=False) + "\n")
    write(f"{base}/plasmarc", ini({
        "Wallpaper": dict(defaultWallpaperTheme=WALL, defaultFileSuffix=".png", defaultWidth=3840, defaultHeight=2160),
        "AdaptiveTransparency": dict(enabled="true")}))
    for folder, panel, dialog in (("", .94, .97), ("translucent/", .82, .92), ("solid/", 1, 1), ("opaque/", 1, 1)):
        surface(f"{base}/{folder}widgets/panel-background.svg", panel, 6, 4, panel=True)
        surface(f"{base}/{folder}dialogs/background.svg", dialog, 9, 8)
        surface(f"{base}/{folder}widgets/tooltip.svg", dialog, 7, 4, border=.8, steps=1)
        if folder != "opaque/":   # o Plasma não procura este arquivo em opaque/
            surface(f"{base}/{folder}widgets/background.svg", dialog, 10, 6, border=.7)

    none, H, T, B = ("Text", 0), "Highlight", "Text", "ButtonBackground"

    def expander(svg):   # triângulo em escada para janelas agrupadas
        for side in SIDES:
            svg.add(f'<g id="group-expander-{side}"><rect width="8" height="8" fill="#000" fill-opacity="0"/>'
                    f'<path {paint(T, .9)} d="{path(grid("......#.|.....##.|....###.|...####.".replace("|", chr(10))) == "#")}"/></g>', 8)

    states(f"{base}/widgets/tasks.svg", {
        "normal": ((T, .06), (T, .14)), "hover": ((H, .16), (H, .6)), "focus": ((H, .34), (H, 1)),
        "attention": (("NeutralText", .28), ("NeutralText", 1)), "minimized": (none, None),
        "progress": (("PositiveText", .30), None)}, 4, gap=1, extra=expander)
    states(f"{base}/widgets/viewitem.svg", {
        "normal": (none, None), "hover": ((H, .20), (H, .8)), "selected": ((H, .30), (H, 1)),
        "selected+hover": ((H, .38), (H, 1))}, 4)
    states(f"{base}/widgets/listitem.svg", {
        "normal": (none, None), "hover": ((H, .20), (H, .8)), "pressed": ((H, .38), (H, 1)),
        "section": ((T, .06), None)}, 4)
    states(f"{base}/widgets/button.svg", {
        "normal": ((B, 1), (H, .45)), "hover": (none, (H, 1)), "focus": (none, (H, 1)),
        "pressed": ((H, .40), (H, 1)), "toolbutton-hover": ((H, .18), (H, .7)),
        "toolbutton-focus": (none, (H, 1)), "toolbutton-pressed": ((H, .36), (H, 1)),
        "mask-normal": ((T, 1), None), "shadow": (("#000000", 0), None)}, 5, 7)
    states(f"{base}/widgets/lineedit.svg", {
        "base": (("ViewBackground", 1), (H, .45)), "hover": (none, (H, .8)), "focus": (none, (H, 1)),
        "focusframe": (none, (H, 1))}, 5, 7, extra=lambda svg: svg.hint("hint-focus-over-base", 4, 4))
    states(f"{base}/widgets/pager.svg", {
        "normal": ((T, .06), (T, .25)), "hover": ((H, .20), (H, .8)), "active": ((H, .45), (H, 1))}, 2, s=4, steps=0)
    for axis in ("horizontal", "vertical"):
        states(f"{base}/widgets/bar_meter_{axis}.svg", {
            "bar-inactive": ((T, .16), None), "bar-active": ((H, 1), None)}, 0, s=2, steps=0,
            extra=lambda svg: svg.hint("hint-bar-size", 6, 6))


# -------------------------------------------------------- bordas das janelas
GLYPHS = {
    "close": """
        ##....##
        ###..###
        .######.
        ..####..
        ..####..
        .######.
        ###..###
        ##....##""",
    "minimize": """
        ........
        ........
        ........
        ........
        ........
        ........
        ########
        ########""",
    "maximize": """
        ########
        ########
        #......#
        #......#
        #......#
        #......#
        #......#
        ########""",
    "restore": """
        ..######
        ..######
        ..#....#
        ######.#
        ######.#
        #....###
        #....#..
        ######..""",
    "keepabove": """
        ########
        ........
        ...##...
        ..####..
        .######.
        ########
        ........
        ........""",
    "keepbelow": """
        ........
        ........
        ########
        .######.
        ..####..
        ...##...
        ........
        ########""",
    "alldesktops": """
        ...##...
        ...##...
        ...##...
        ########
        ########
        ...##...
        ...##...
        ...##...""",
    "shade": """
        ########
        ########
        ........
        ........
        ...##...
        ..####..
        .######.
        ........""",
    "help": """
        .#####..
        ##...##.
        .....##.
        ...###..
        ...##...
        ........
        ...##...
        ...##...""",
}
BAR, EDGE, BTN = 30, 4, 18     # barra de título, borda lateral e botão


def button_svg(name):
    hot = C["red"] if name == "close" else C["ink"]
    hot_ink = C["ink"] if name == "close" else C["brand"]
    # estado: (fundo, borda, símbolo, opacidade)
    table = {"active": (C["hot"], C["ink"], C["ink"], 1), "inactive": (C["window"], C["dim"], C["muted"], 1),
             "hover": (hot, C["ink"], hot_ink, 1), "hover-inactive": (hot, C["ink"], hot_ink, 1),
             "pressed": (C["yellow"], C["ink"], C["ink"], 1), "pressed-inactive": (C["yellow"], C["ink"], C["ink"], 1),
             "deactivated": (C["brand"], C["ink"], C["ink"], .4), "deactivated-inactive": (C["window"], C["dim"], C["muted"], .4)}
    glyph = path(np.pad(grid(GLYPHS[name]) == "#", 5))
    body = "".join(
        f'<g id="{state}-center" transform="translate({i * 24},0)" opacity="{op}"><rect width="{BTN}" height="{BTN}" fill="{edge}"/>'
        f'<rect x="1" y="1" width="{BTN - 2}" height="{BTN - 2}" fill="{bg}"/><path d="{glyph}" fill="{fg}"/></g>'
        for i, (state, (bg, edge, fg, op)) in enumerate(table.items()))
    w = len(table) * 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{BTN}" viewBox="0 0 {w} {BTN}" '
            f'shape-rendering="crispEdges">{body}</svg>\n')


def title_lines(w, h):
    """Trama da barra de título: riscos finos e uma linha firme em cima e embaixo."""
    fine, firm = np.zeros((h, w), bool), np.zeros((h, w), bool)
    fine[2:-2:2] = True
    firm[[3, h - 4]] = True
    return fine, firm


def window_frame(svg, prefix, active):
    """Moldura cheia, com a sombra dura embutida à direita e embaixo."""
    side, drop, foot = 8, 8, 8
    w, h = 2 * side + MID, BAR + MID + foot
    shape = plate((w, h), 0, 2, corners="tl tr")
    inner = np.zeros((h, w), bool)
    inner[BAR:h - EDGE, EDGE:w - EDGE] = True
    bar = shape.copy()
    bar[BAR:] = False
    body = plate((w, h), 1, 2, corners="tl tr")
    face, line = (C["brand"], C["ink"]) if active else (C["deep"], C["ink"])
    fine, firm = title_lines(w, h)
    fine[BAR - 2:], firm[:] = False, False
    firm[[4, BAR - 5]] = True
    margin = np.zeros((h, w), bool)
    margin[:, EDGE:w - EDGE] = True
    grown = np.pad(shape, ((0, drop), (0, drop)))
    cast = np.roll(grown, (drop, drop), (0, 1)) & ~grown
    fit = lambda m: np.pad(m, ((0, drop), (0, drop)))
    hairline = np.zeros((h, w), bool)     # separa o conteúdo da moldura
    hairline[BAR - 1:h - EDGE + 1, EDGE - 1:w - EDGE + 1] = True
    layers = [(cast, ("#000000", .5)), (fit(shape), (line, 1)), (fit(body), (face, 1)),
              (fit(fine & bar & body), (C["ink"], .10)), (fit(firm & margin), (C["ink"] if active else C["dim"], .55 if active else .8)),
              (fit(hairline), (line, 1)), (fit(inner), (C["window"], 1))]
    slices(svg, prefix, layers, side, BAR, side + drop, foot + drop)


def window_decoration():
    base, svg = f"aurorae/themes/{SCHEME}", Svg()
    window_frame(svg, "decoration-", True)
    window_frame(svg, "decoration-inactive-", False)
    tall = BAR - 2
    for prefix, face, ink, op in (("decoration-maximized-", C["brand"], C["ink"], .55),
                                  ("decoration-maximized-inactive-", C["deep"], C["dim"], .8)):
        fine, firm = title_lines(MID, tall)
        svg.add(f'<g id="{prefix}center"><rect width="{MID}" height="{tall}" fill="{face}"/>'
                f'<path {paint(C["ink"], .10)} d="{path(fine)}"/><path {paint(ink, op)} d="{path(firm)}"/></g>', tall)
    svg.hint("hint-stretch-borders", 4, 4)
    svg.save(f"{base}/decoration.svg")
    for name in GLYPHS:
        write(f"{base}/{name}.svg", button_svg(name))
    write(f"{base}/metadata.json", json.dumps({
        "KPackageStructure": "aurorae",
        "KPlugin": {"Id": SCHEME, "Name": NAME, "Version": VERSION, "License": LICENSE, "EnabledByDefault": True,
                    "Authors": [{"Name": AUTHOR}]}}, indent=4) + "\n")
    write(f"{base}/metadata.desktop", ini({"Desktop Entry": {
        "Name": NAME, "X-KDE-PluginInfo-Name": SCHEME, "X-KDE-PluginInfo-Version": VERSION,
        "X-KDE-PluginInfo-License": LICENSE}}))
    edge = (BAR - BTN) // 2
    write(f"{base}/{SCHEME}rc", ini({
        "General": dict(ActiveTextColor=rgb(C["on_brand"]), InactiveTextColor=rgb(C["text"]), TitleAlignment="Left",
                        TitleVerticalAlignment="Center", UseTextShadow="false", Shadow="true", Animation=0),
        "Layout": dict(BorderLeft=EDGE, BorderRight=EDGE, BorderBottom=EDGE, TitleEdgeTop=edge, TitleEdgeBottom=edge,
                       TitleEdgeLeft=10, TitleEdgeRight=8, TitleEdgeTopMaximized=edge - 1, TitleEdgeBottomMaximized=edge - 1,
                       TitleEdgeLeftMaximized=8, TitleEdgeRightMaximized=6, TitleBorderLeft=6, TitleBorderRight=8,
                       TitleHeight=BTN, ButtonWidth=BTN, ButtonHeight=BTN, ButtonSpacing=4, ButtonMarginTop=0,
                       ExplicitButtonSpacer=8, PaddingTop=0, PaddingBottom=8, PaddingLeft=0, PaddingRight=8)}))


# --------------------------------------------------------------- tema global
SPLASH = """import QtQuick

// Autoteste de um micro de 8 bits: cada etapa do login escreve mais uma linha.
Rectangle {
    id: root
    color: "@view@"

    property int stage
    readonly property int px: Math.max(2, Math.round(height / 540))
    readonly property var lines: [
        "COS RETRO 80   ROM BIOS 1.0",
        "MEMORIA ................ OK",
        "VIDEO .................. OK",
        "TECLADO ................ OK",
        "MONTANDO DISCO A:....... OK",
        "CARREGANDO AREA DE TRABALHO"
    ]

    FontLoader { id: vt; source: "fonts/VT323-Regular.ttf" }

    Column {
        id: log
        anchors.centerIn: parent
        spacing: 2 * root.px

        Row {
            spacing: 0
            bottomPadding: 12 * root.px
            Repeater {
                model: [@stripes@]
                Rectangle { required property string modelData; width: 34.5 * root.px; height: 4 * root.px; color: modelData }
            }
        }
        Repeater {
            model: root.lines
            Text {
                required property int index
                required property string modelData
                text: modelData
                opacity: root.stage > index - 1 ? 1 : 0
                color: index === 0 ? "@hot@" : "@brand@"
                font { family: vt.name; pixelSize: 16 * root.px }
            }
        }
        Item { width: 1; height: 8 * root.px }
        Row {
            spacing: 2 * root.px
            Repeater {
                model: 12
                Rectangle {
                    required property int index
                    width: 12.5 * root.px; height: 10 * root.px
                    color: root.stage * 2 > index ? "@brand@" : "@deep@"
                }
            }
        }
        Item { width: 1; height: 4 * root.px }
        Rectangle {   // cursor
            width: 8 * root.px; height: 14 * root.px
            color: "@brand@"
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                PropertyAction { value: 1 }
                PauseAnimation { duration: 500 }
                PropertyAction { value: 0 }
                PauseAnimation { duration: 500 }
            }
        }
    }

    // scanlines
    Column {
        anchors.fill: parent
        spacing: root.px
        Repeater {
            model: Math.ceil(root.height / (2 * root.px))
            Rectangle { width: root.width; height: root.px; color: "#000000"; opacity: 0.22 }
        }
    }
}
"""

LAYOUT = """// Só é usado se você marcar "layout da área de trabalho" ao aplicar o tema.
var panel = new Panel;
panel.location = "bottom";
panel.height = 2 * Math.round(gridUnit * 2.5 / 2);
panel.floating = true;

var kickoff = panel.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "start-here-@slug@");

panel.addWidget("org.kde.plasma.pager");
var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", ["preferred://filemanager", "preferred://browser",
    "applications:org.kde.konsole.desktop", "applications:systemsettings.desktop",
    "applications:org.kde.plasma-systemmonitor.desktop"]);
panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");

var all = desktopsForActivity(currentActivity());
for (var i = 0; i < all.length; i++) {
    all[i].wallpaperPlugin = "org.kde.image";
}
"""


def global_theme():
    base = f"plasma/look-and-feel/{LNF}"
    write(f"{base}/metadata.json", json.dumps({
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {"Id": LNF, "Name": NAME, "Version": VERSION, "License": LICENSE, "Category": "",
                    "Description": "Anos 80: fósforo verde, pixel art e listras de micro de 8 bits",
                    "Authors": [{"Name": AUTHOR}]},
        "X-Plasma-APIVersion": "2"}, indent=4, ensure_ascii=False) + "\n")
    write(f"{base}/contents/defaults", ini({
        "kdeglobals][KDE": dict(widgetStyle="Breeze"), "kdeglobals][General": dict(ColorScheme=SCHEME),
        "kdeglobals][Icons": dict(Theme=ICONS),
        "plasmarc][Theme": dict(name=STYLE), "Wallpaper": dict(Image=WALL),
        "kcminputrc][Mouse": dict(cursorTheme=CURSOR),
        "kwinrc][org.kde.kdecoration2": dict(library="org.kde.kwin.aurorae.v2", theme=f"__aurorae__svg__{SCHEME}"),
        "ksplashrc][KSplash": dict(Theme=LNF)}))
    splash = SPLASH.replace("@stripes@", ", ".join(f'"{c}"' for c in STRIPES))
    for key in ("view", "brand", "hot", "deep"):
        splash = splash.replace(f"@{key}@", C[key])
    write(f"{base}/contents/splash/Splash.qml", splash)
    fonts = OUT / base / "contents/splash/fonts"
    fonts.mkdir(parents=True, exist_ok=True)
    for file in ("VT323-Regular.ttf", "OFL.txt"):
        shutil.copy(ROOT / "fonts/vt323" / file, fonts)
    write(f"{base}/contents/layouts/org.kde.plasma.desktop-layout.js", LAYOUT.replace("@slug@", SLUG))
    for shot, name in (("previa.png", "preview.png"), ("area-de-trabalho.png", "fullscreenpreview.png")):
        src = SHOTS / shot
        if src.exists():
            dst = OUT / base / "contents/previews" / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)


def build():
    color_scheme()
    plasma_style()
    window_decoration()
    global_theme()
