"""Konsole, Alacritty, btop, fastfetch, fish, MangoHud e VS Code."""
import json
import zipfile

import numpy as np
from PIL import Image

from .palette import ANSI, ANSI_HI, C, channels, contrast, LICENSE, NAME, OUT, SCHEME, SLUG as ID, STRIPES, VERSION, ini, rgb, write


def tube():
    """Fundo do Konsole: linhas de varredura e cantos mais escuros, como num monitor de tubo.

    O Konsole estica a imagem até o tamanho da janela, sem suavizar. Por isso as linhas são um degradê
    numa imagem bem alta: em qualquer tamanho sobram amostras boas, sem ondulações.
    """
    w, h, lines = 1280, 2160, 120
    y, x = np.mgrid[0:h, 0:w]
    u, v = (x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1
    glow = 2.30 - .55 * (u ** 2 + v ** 2) - .80 * (u * v) ** 2          # centro aceso, cantos apagados
    scan = 1 - .68 * (.5 + .5 * np.cos(2 * np.pi * lines * y / h))
    image = np.array(channels(C["view"]))[None, None] * (glow * scan)[..., None]
    image += np.random.default_rng(80).uniform(-.5, .5, (h, w, 1))      # evita faixas visíveis no degradê
    image = np.clip(np.round(image), 0, 255).astype(np.uint8)
    peak = "#" + "".join(f"{c:02x}" for c in image.reshape(-1, 3).max(0))
    if low := [n for n in ("text", "muted", "red") if contrast(C[n], peak) < 4.5]:
        raise SystemExit(f"Contraste insuficiente sobre o fundo do Konsole: {low}")
    path = OUT / "konsole" / f"{SCHEME}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).save(path, optimize=True)


def konsole():
    tube()
    colors = {"Background": C["view"], "BackgroundFaint": C["view"], "BackgroundIntense": C["view"],
              "Foreground": C["text"], "ForegroundFaint": C["muted"], "ForegroundIntense": ANSI_HI[7]}
    for i in range(8):
        colors.update({f"Color{i}": ANSI[i], f"Color{i}Faint": ANSI[i], f"Color{i}Intense": ANSI_HI[i]})
    data = {k: dict(Color=rgb(v)) for k, v in colors.items()}
    data["General"] = dict(Description=NAME, Opacity=1, Blur="false", FillStyle="Stretch", WallpaperOpacity=1,
                           **{"Wallpaper[$e]": f"$HOME/.local/share/konsole/{SCHEME}.png"})
    write(f"konsole/{SCHEME}.colorscheme", ini(data))
    write(f"konsole/{SCHEME}.profile", ini({
        "General": dict(Name=NAME, Parent="FALLBACK/", TerminalMargin=10),
        "Appearance": dict(ColorScheme=SCHEME, Font="FantasqueSansM Nerd Font Mono,12,-1,5,400,0,0,0,0,0"),
        "Cursor Options": dict(CursorShape=0, UseCustomCursorColor="true", CustomCursorColor=rgb(C["brand"]))}))


def alacritty():
    names = "black red green yellow blue magenta cyan white".split()
    table = lambda title, colors: f"[colors.{title}]\n" + "".join(f'{n} = "{c}"\n' for n, c in zip(names, colors))
    write(f"config/alacritty/{ID}.toml",
          f'# Em alacritty.toml:  [general]  import = ["~/.config/alacritty/{ID}.toml"]\n'
          f'[colors.primary]\nbackground = "{C["view"]}"\nforeground = "{C["text"]}"\n\n'
          f'[colors.cursor]\ntext = "{C["view"]}"\ncursor = "{C["hot"]}"\n\n'
          f'[colors.selection]\ntext = "{C["on_brand"]}"\nbackground = "{C["brand"]}"\n\n'
          + table("normal", ANSI) + "\n" + table("bright", ANSI_HI))


def btop():
    v = dict(main_bg=C["view"], main_fg=C["text"], title=C["text"], hi_fg=C["hot"], selected_bg=C["brand"], selected_fg=C["on_brand"],
             inactive_fg=ANSI_HI[0], graph_text=C["muted"], meter_bg=C["button"], proc_misc=C["teal"], cpu_box=C["dim"],
             mem_box=C["dim"], net_box=C["dim"], proc_box=C["dim"], div_line=C["button_alt"])
    for key, ramp in dict(temp=("brand", "yellow", "red"), cpu=("brand", "yellow", "red"), free=("button_alt", "dim", "brand"),
                          cached=("button_alt", "teal", "teal"), available=("button_alt", "yellow", "yellow"),
                          used=("button_alt", "brand", "hot"), download=("button_alt", "teal", "teal"),
                          upload=("button_alt", "orange", "orange"), process=("dim", "brand", "hot")).items():
        v.update({f"{key}_{pos}": C[c] for pos, c in zip(("start", "mid", "end"), ramp)})
    write(f"config/btop/themes/{ID}.theme", "".join(f'theme[{k}]="{c}"\n' for k, c in v.items()))


LOGO = """$1 .----------------.
$1 |$2 .------------. $1|
$1 |$2 |$3 C:\\>COS    $2| $1|
$1 |$2 |$3 PRONTO.    $2| $1|
$1 |$2 |$3 _          $2| $1|
$1 |$2 '------------' $1|
$1 |  $4==$5==$6==$1        $1|
$1 '-+------------+-'
$1.--+------------+--.
$1| $4o$1 ::::  [__][__] |
$1'------------------'
"""


def fastfetch():
    row = lambda kind, key: {"type": kind, "key": key}
    write(f"config/fastfetch/{ID}.txt", LOGO.replace("\\\\", "\\"))
    write(f"config/fastfetch/{ID}.jsonc", json.dumps({
        "$schema": "https://github.com/fastfetch-cli/fastfetch/raw/dev/doc/json_schema.json",
        "logo": {"type": "file", "source": f"~/.config/fastfetch/{ID}.txt", "padding": {"top": 1, "right": 3},
                 "color": dict(zip("123456", (C["brand"], C["dim"], C["hot"], C["red"], C["yellow"], C["teal"])))},
        "display": {"separator": "  ", "key": {"width": 12}, "color": {"keys": C["brand"], "title": C["hot"]}},
        "modules": ["title", {"type": "custom", "format": "".join(f"{{#{c}}}▀▀▀▀▀▀" for c in STRIPES) + "{#}"},
                    row("os", "SISTEMA"), row("kernel", "KERNEL"), row("uptime", "LIGADO HÁ"), row("packages", "PACOTES"),
                    row("shell", "SHELL"), row("wm", "JANELAS"), row("cpu", "CPU"), row("gpu", "GPU"),
                    row("memory", "MEMÓRIA"), row("disk", "DISCO")]}, indent=2, ensure_ascii=False) + "\n")


def fish():
    h = lambda c: C[c].lstrip("#")
    v = {"normal": "normal", "command": h("hot"), "keyword": f'{h("hot")} --bold', "quote": h("orange"), "redirection": h("teal"),
         "end": h("yellow"), "error": h("red"), "param": h("text"), "option": h("teal"), "comment": h("muted"), "operator": h("teal"),
         "escape": h("yellow"), "autosuggestion": ANSI_HI[0].lstrip("#"), "cwd": h("hot"), "cwd_root": h("red"), "user": h("teal"),
         "host": h("text"), "host_remote": h("orange"), "valid_path": "--underline", "cancel": h("red"),
         "selection": f'{h("on_brand")} --background={h("brand")}', "search_match": f'--background={h("button_alt")}'}
    pager = {"progress": h("muted"), "prefix": f'{h("hot")} --bold', "completion": h("text"), "description": h("muted"),
             "selected_background": f'--background={h("brand")}', "selected_prefix": h("on_brand"), "selected_completion": h("on_brand"),
             "selected_description": h("on_brand")}
    write(f"config/fish/themes/{ID}.theme", f"# name: '{NAME}'\n"
          + "".join(f"fish_color_{k} {c}\n" for k, c in v.items())
          + "".join(f"fish_pager_color_{k} {c}\n" for k, c in pager.items()))


def mangohud():
    h = lambda c: C[c].lstrip("#")
    write(f"config/MangoHud/{ID}.conf", f"# Uso: MANGOHUD_CONFIGFILE=~/.config/MangoHud/{ID}.conf mangohud jogo\n"
          "fps\nframetime\nframe_timing\ncpu_stats\ncpu_temp\ngpu_stats\ngpu_temp\nram\nvram\nhud_compact\n"
          f"background_color={h('view')}\nbackground_alpha=0.7\nround_corners=0\ntext_color={h('text')}\ncpu_color={h('teal')}\n"
          f"gpu_color={h('hot')}\nvram_color={h('yellow')}\nram_color={h('orange')}\nframetime_color={h('hot')}\nengine_color={h('muted')}\n")


def vscode():
    ui = {}
    def put(color, keys):
        ui.update({k: color for k in keys.split()})
    put(C["view"], "editor.background terminal.background editorGutter.background tab.activeBackground breadcrumb.background input.background panel.background")
    put(C["window"], "sideBar.background activityBar.background titleBar.activeBackground titleBar.inactiveBackground statusBar.background "
        "statusBar.noFolderBackground tab.inactiveBackground editorGroupHeader.tabsBackground sideBarSectionHeader.background")
    put(C["window_alt"], "editorWidget.background editorSuggestWidget.background editorHoverWidget.background menu.background "
        "dropdown.background quickInput.background notifications.background")
    put(C["button_alt"], "sideBar.border activityBar.border statusBar.border tab.border panel.border editorGroup.border "
        "editorGroupHeader.tabsBorder input.border dropdown.border editorWidget.border menu.border")
    put(C["brand"], "focusBorder button.background badge.background activityBarBadge.background tab.activeBorderTop statusBarItem.remoteBackground "
        "list.activeSelectionBackground editorSuggestWidget.selectedBackground menu.selectionBackground progressBar.background statusBar.debuggingBackground")
    put(C["on_brand"], "button.foreground badge.foreground activityBarBadge.foreground list.activeSelectionForeground menu.selectionForeground "
        "editorSuggestWidget.selectedForeground statusBarItem.remoteForeground statusBar.debuggingForeground")
    put(C["text"], "foreground tab.activeForeground editor.foreground sideBar.foreground titleBar.activeForeground activityBar.foreground terminal.foreground input.foreground")
    put(C["muted"], "tab.inactiveForeground titleBar.inactiveForeground statusBar.foreground activityBar.inactiveForeground descriptionForeground "
        "input.placeholderForeground breadcrumb.foreground")
    put(C["hot"], "editorCursor.foreground terminalCursor.foreground textLink.foreground editorLineNumber.activeForeground panelTitle.activeBorder")
    put(C["teal"], "textLink.activeForeground editorInfo.foreground gitDecoration.renamedResourceForeground")
    ui.update({"button.hoverBackground": C["hot"], "editorLineNumber.foreground": ANSI_HI[0], "editor.lineHighlightBackground": C["window"],
               "editor.selectionBackground": C["brand"] + "40", "editor.findMatchBackground": C["orange"] + "66",
               "editor.findMatchHighlightBackground": C["orange"] + "33", "editor.wordHighlightBackground": C["teal"] + "26",
               "list.hoverBackground": C["button"], "list.inactiveSelectionBackground": C["button_alt"],
               "editorIndentGuide.background1": C["button"], "editorIndentGuide.activeBackground1": C["brand"],
               "editorError.foreground": C["red"], "editorWarning.foreground": C["orange"], "gitDecoration.modifiedResourceForeground": C["orange"],
               "gitDecoration.untrackedResourceForeground": C["brand"], "gitDecoration.addedResourceForeground": C["brand"],
               "gitDecoration.deletedResourceForeground": C["red"], "gitDecoration.ignoredResourceForeground": ANSI_HI[0],
               "scrollbarSlider.background": C["muted"] + "33", "scrollbarSlider.hoverBackground": C["hot"] + "66"})
    for i, n in enumerate("Black Red Green Yellow Blue Magenta Cyan White".split()):
        ui[f"terminal.ansi{n}"], ui[f"terminal.ansiBright{n}"] = ANSI[i], ANSI_HI[i]
    token = lambda color, scope, style=None: {"scope": scope.split(", "), "settings": {"foreground": color, **({"fontStyle": style} if style else {})}}
    theme = {"name": NAME, "type": "dark", "semanticHighlighting": True, "colors": ui, "tokenColors": [
        token(C["muted"], "comment, punctuation.definition.comment", "italic"),
        token(C["hot"], "keyword, storage, storage.type, keyword.control, entity.name.tag"),
        token(C["teal"], "entity.name.function, support.function, meta.function-call, keyword.operator"),
        token(C["orange"], "string, string.quoted, markup.inline.raw"),
        token(C["yellow"], "constant, constant.numeric, constant.language, support.constant"),
        token(C["brand"], "entity.name.type, entity.name.class, support.type, support.class, entity.other.attribute-name"),
        token(C["text"], "variable, variable.other, punctuation, meta.brace"),
        token(C["soft"], "variable.parameter, variable.language, support.type.property-name"),
        token(C["red"], "invalid, markup.deleted"), token(C["brand"], "markup.inserted"),
        token(C["hot"], "markup.heading, entity.name.section", "bold")]}
    package = {"name": f"{ID}-theme", "displayName": NAME, "description": "Fósforo verde e listras dos anos 80", "version": VERSION,
               "publisher": "cosretro80", "license": LICENSE, "engines": {"vscode": "^1.70.0"}, "categories": ["Themes"],
               "contributes": {"themes": [{"label": NAME, "uiTheme": "vs-dark", "path": "./theme.json"}]}}
    manifest = (f'<?xml version="1.0" encoding="utf-8"?><PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">'
                f'<Metadata><Identity Language="en-US" Id="{package["name"]}" Version="{VERSION}" Publisher="cosretro80"/>'
                f'<DisplayName>{NAME}</DisplayName><Description>{package["description"]}</Description><Categories>Themes</Categories></Metadata>'
                f'<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/>'
                f'<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets></PackageManifest>')
    types = ('<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="json" ContentType="application/json"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>')
    path = OUT / "vscode" / f"{ID}.vsix"
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in (("extension.vsixmanifest", manifest), ("[Content_Types].xml", types),
                           ("extension/package.json", json.dumps(package, indent=2)), ("extension/theme.json", json.dumps(theme, indent=2))):
            z.writestr(name, text)


def build():
    for make in (konsole, alacritty, btop, fastfetch, fish, mangohud, vscode):
        make()
