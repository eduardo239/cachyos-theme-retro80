"""Ícones em pixel art: pastas, lugares e ferramentas do sistema; o resto vem do Breeze Dark."""
import numpy as np

from .palette import C, ICONS, NAME, ROOT, SLUG, ini, write
from .pixel import Px, grid, path

# símbolos de 16x16, numa cor só: barras laterais, menus e etiqueta das pastas grandes
S = {}


def sym(*names):
    def add(draw):
        p = Px(16)
        draw(p)
        for n in names:
            S[n] = p.a == "#"
        return draw
    return add


def ring(p, x, y, w, h):
    return p.rect(x, y, w, h, "#").rect(x + 1, y + 1, w - 2, h - 2, ".")


sym("folder")(lambda p: ring(ring(p, 1, 3, 6, 4), 1, 5, 14, 9).rect(2, 4, 4, 2, "."))
sym("documents")(lambda p: ring(p, 3, 1, 10, 14).rect(5, 4, 6, 1, "#").rect(5, 7, 6, 1, "#").rect(5, 10, 4, 1, "#"))
sym("download")(lambda p: p.rect(7, 1, 2, 8, "#").rect(4, 6, 8, 1, "#").rect(5, 7, 6, 1, "#").rect(6, 8, 4, 1, "#").rect(7, 9, 2, 1, "#").rect(2, 13, 12, 2, "#"))
sym("pictures")(lambda p: ring(p, 1, 2, 14, 12).rect(10, 4, 2, 2, "#").line(2, 11, 5, 8, "#").line(5, 8, 9, 12, "#").line(9, 10, 11, 8, "#").line(11, 8, 13, 10, "#"))
sym("music")(lambda p: p.rect(5, 2, 9, 2, "#").rect(5, 2, 1, 10, "#").rect(13, 2, 1, 8, "#").rect(2, 11, 4, 3, "#").rect(10, 9, 4, 3, "#"))
sym("videos")(lambda p: ring(p, 1, 3, 14, 10).rect(6, 5, 1, 6, "#").rect(7, 6, 1, 4, "#").rect(8, 7, 1, 2, "#").rect(3, 1, 2, 2, "#").rect(11, 1, 2, 2, "#"))
sym("desktop")(lambda p: ring(p, 1, 2, 14, 10).rect(3, 4, 5, 1, "#").rect(3, 6, 3, 1, "#").rect(7, 12, 2, 2, "#").rect(4, 14, 8, 1, "#"))
sym("home")(lambda p: p.line(1, 8, 7, 2, "#").line(8, 2, 14, 8, "#").rect(3, 7, 1, 8, "#").rect(12, 7, 1, 8, "#").rect(3, 14, 10, 1, "#").rect(6, 10, 4, 4, "#"))
sym("templates")(lambda p: ring(ring(p, 5, 1, 10, 11), 1, 4, 10, 11).rect(3, 7, 6, 1, "#").rect(3, 10, 4, 1, "#"))
sym("public")(lambda p: p.rect(7, 1, 2, 9, "#").rect(6, 2, 4, 1, "#").rect(5, 3, 6, 1, "#").rect(4, 4, 8, 1, "#").rect(1, 8, 2, 7, "#").rect(13, 8, 2, 7, "#").rect(1, 13, 14, 2, "#"))
sym("games")(lambda p: ring(p, 1, 4, 14, 9).rect(4, 7, 3, 1, "#").rect(5, 6, 1, 3, "#").rect(9, 9, 2, 2, "#").rect(11, 6, 2, 2, "#"))
sym("code")(lambda p: p.line(5, 4, 1, 8, "#").line(1, 8, 5, 12, "#").line(10, 4, 14, 8, "#").line(14, 8, 10, 12, "#").line(9, 3, 6, 13, "#"))
sym("cloud")(lambda p: p.rect(5, 3, 5, 1, "#").rect(4, 4, 1, 2, "#").rect(10, 4, 1, 2, "#").rect(2, 6, 2, 1, "#").rect(1, 7, 1, 4, "#").rect(2, 11, 12, 1, "#").rect(14, 8, 1, 3, "#").rect(11, 6, 2, 1, "#").rect(13, 7, 1, 1, "#"))
sym("favorites")(lambda p: ring(p, 3, 1, 10, 13).rect(4, 13, 8, 1, ".").line(3, 14, 7, 10, "#").line(8, 10, 12, 14, "#"))
sym("network")(lambda p: ring(ring(ring(p, 5, 1, 6, 5), 1, 10, 5, 5), 10, 10, 5, 5).rect(7, 6, 1, 2, "#").rect(3, 8, 10, 1, "#").rect(3, 8, 1, 2, "#").rect(12, 8, 1, 2, "#"))
sym("recent")(lambda p: p.rect(5, 1, 6, 1, "#").rect(5, 14, 6, 1, "#").rect(1, 5, 1, 6, "#").rect(14, 5, 1, 6, "#").line(4, 2, 2, 4, "#").line(11, 2, 13, 4, "#").line(2, 11, 4, 13, "#").line(13, 11, 11, 13, "#").rect(7, 4, 1, 5, "#").rect(7, 8, 4, 1, "#"))
sym("locked")(lambda p: p.rect(2, 7, 12, 8, "#").rect(5, 2, 6, 1, "#").rect(4, 3, 1, 4, "#").rect(11, 3, 1, 4, "#").rect(7, 10, 2, 3, "."))
sym("trash")(lambda p: ring(p, 3, 4, 10, 11).rect(1, 3, 14, 1, "#").rect(6, 1, 4, 2, "#").rect(6, 7, 1, 5, "#").rect(9, 7, 1, 5, "#"))
sym("trash-full")(lambda p: p.rect(3, 4, 10, 11, "#").rect(1, 3, 14, 1, "#").rect(6, 1, 4, 2, "#").rect(6, 7, 1, 5, ".").rect(9, 7, 1, 5, "."))

sym("disk")(lambda p: ring(p, 1, 4, 14, 8).rect(3, 9, 6, 1, "#").rect(11, 6, 2, 2, "#").rect(3, 12, 2, 1, "#").rect(11, 12, 2, 1, "#"))
sym("floppy")(lambda p: ring(ring(ring(p, 1, 1, 14, 14), 4, 1, 8, 5), 4, 8, 8, 7).rect(9, 2, 1, 3, "#").rect(6, 11, 4, 1, "#"))
sym("disc")(lambda p: p.rect(5, 1, 6, 1, "#").rect(5, 14, 6, 1, "#").rect(1, 5, 1, 6, "#").rect(14, 5, 1, 6, "#").line(4, 2, 2, 4, "#").line(11, 2, 13, 4, "#").line(2, 11, 4, 13, "#").line(13, 11, 11, 13, "#").rect(6, 6, 4, 4, "#").rect(7, 7, 2, 2, "."))
sym("tape")(lambda p: ring(ring(p, 1, 3, 14, 10), 3, 5, 10, 5).rect(5, 7, 1, 1, "#").rect(10, 7, 1, 1, "#").rect(5, 11, 6, 1, "#"))
sym("help")(lambda p: p.stamp(4, 2, ".######.|##....##|......##|....###.|...##...|...##...|........|........|...##...|...##...".replace("|", "\n"), "#"))
sym("globe")(lambda p: p.rect(5, 1, 6, 1, "#").rect(5, 14, 6, 1, "#").rect(1, 5, 1, 6, "#").rect(14, 5, 1, 6, "#").line(4, 2, 2, 4, "#").line(11, 2, 13, 4, "#").line(2, 11, 4, 13, "#").line(13, 11, 11, 13, "#").rect(1, 7, 14, 1, "#").rect(7, 1, 1, 14, "#"))

DEVICE_SYMBOLS = {   # a mesma lista de nomes dos ícones grandes, por símbolo
    "desktop": "computer computer-laptop video-display",
    "disk": "drive-harddisk drive-harddisk-root drive-harddisk-system drive-harddisk-solidstate drive-multidisk",
    "floppy": "media-floppy drive-removable-media drive-removable-media-usb media-removable media-flash",
    "disc": "media-optical drive-optical media-optical-audio", "tape": "media-tape audio-x-generic",
}
APP_SYMBOLS = {"help": "help-browser system-help help-about", "globe": "internet-web-browser web-browser"}

PLACES = {
    "folder": "folder inode-directory", "documents": "folder-documents folder-text folder-txt",
    "download": "folder-download folder-downloads", "pictures": "folder-pictures folder-picture folder-images folder-image",
    "music": "folder-music folder-sound", "videos": "folder-videos folder-video", "desktop": "user-desktop folder-desktop desktop",
    "home": "user-home folder-home", "templates": "folder-templates", "public": "folder-publicshare folder-public",
    "games": "folder-games", "code": "folder-development folder-script folder-git folder-html", "cloud": "folder-cloud",
    "favorites": "folder-favorites folder-bookmark", "network": "folder-network folder-remote",
    "recent": "folder-recent folder-open-recent document-open-recent-folder", "locked": "folder-locked folder-encrypted",
}


def folder(symbol, opened=False):
    p = Px(32)
    p.box(2, 5, 13, 8, "M", notch=1).box(2, 8, 28, 19, "M", notch=1).rect(3, 9, 26, 1, "G")
    if opened:
        p.rect(6, 10, 20, 7, "L").rect(8, 12, 14, 1, "M").rect(8, 14, 10, 1, "M")
        p.box(1, 15, 30, 12, "G", notch=1)
        return p.rect(3, 16, 26, 1, "L").rect(3, 25, 26, 1, "M")
    p.box(2, 11, 28, 16, "G", notch=1).rect(4, 12, 24, 1, "L").rect(28, 13, 1, 12, "M").rect(4, 25, 24, 1, "M")
    if symbol == "folder":     # puxador de gaveta, como no Workbench
        return p.rect(12, 17, 8, 4, "K").rect(13, 17, 6, 2, "L")
    mark = S[symbol][1:15, 1:15]
    return p.stamp(9, 12, np.where(mark, "K", "."))


# ------------------------------------------------------ ferramentas do sistema
APPS, DEVICES = {}, {}


def app(names, table=APPS):
    def add(draw):
        p = Px(32)
        draw(p)
        for n in names.split():
            table[n] = p
        return draw
    return add


def screen(p, x=3, y=3, w=26, h=20):
    """Monitor de tubo com pé."""
    p.box(x, y, w, h, "G", notch=1).rect(x + 2, y + 1, w - 4, 1, "L").rect(x + w - 2, y + 2, 1, h - 4, "M")
    p.box(x + 3, y + 3, w - 6, h - 7, "D", notch=1)
    return p.box(x + 5, y + h, w - 10, 3, "M").box(x + 2, y + h + 2, w - 4, 4, "G").rect(x + 3, y + h + 3, w - 6, 1, "L")


@app("utilities-terminal konsole org.kde.konsole terminal Alacritty kitty yakuake")
def _(p):
    screen(p).stamp(8, 9, "L...|.L..|..L.|.L..|L...".replace("|", "\n")).rect(14, 13, 5, 1, "L").rect(27 - 6, 20, 3, 1, "R")


@app("system-file-manager org.kde.dolphin dolphin file-manager")
def _(p):    # arquivo de duas gavetas
    p.box(4, 2, 24, 27, "M", notch=1).rect(6, 3, 20, 1, "G").box(6, 29, 4, 2, "K").box(22, 29, 4, 2, "K")
    for y in (5, 17):
        p.box(6, y, 20, 11, "G").rect(7, y + 1, 18, 1, "L").rect(7, y + 9, 18, 1, "M").box(12, y + 5, 8, 3, "K").rect(13, y + 5, 6, 1, "L").rect(10, y + 3, 12, 1, "K")


@app("preferences-system systemsettings org.kde.systemsettings preferences-desktop")
def _(p):    # painel de controle deslizante
    p.box(2, 3, 28, 26, "D", notch=2).box(4, 5, 24, 22, "G", notch=1).rect(6, 6, 20, 1, "L")
    for x, y, k in ((9, 12, "R"), (15, 18, "Y"), (21, 10, "T")):
        p.rect(x, 9, 2, 15, "K").box(x - 2, y, 6, 5, k).rect(x - 1, y + 1, 4, 1, "W")


@app("utilities-system-monitor org.kde.plasma-systemmonitor ksysguard")
def _(p):
    screen(p)
    for i, h in enumerate((3, 5, 4, 8, 6, 9, 5)):
        p.rect(8 + i * 2 + i // 3, 18 - h, 2, h, "GGGYGRG"[i] if h > 7 else "G")


@app("accessories-calculator org.kde.kcalc kcalc")
def _(p):
    p.box(6, 2, 20, 28, "G", notch=1).rect(8, 3, 16, 1, "L").rect(24, 4, 1, 24, "M").box(8, 5, 16, 6, "D").rect(18, 7, 4, 2, "L")
    for j in range(4):
        for i in range(4):
            p.box(8 + i * 4, 13 + j * 4, 4, 3, "O" if i == 3 else "L" if j < 3 else "M")


@app("accessories-text-editor kwrite org.kde.kwrite text-editor")
def _(p):
    p.box(4, 3, 19, 26, "L", notch=1).rect(5, 27, 17, 1, "M")
    for y in range(8, 25, 3):
        p.rect(7, y, 13 if y % 2 else 10, 1, "M")
    for i in range(3):
        p.rect(8 + i * 5, 1, 2, 4, "K")
    for i in range(14):            # lápis
        x, y = 29 - i, 9 + i
        p.rect(x - 2, y - 1, 4, 3, "K")
    for i in range(12):
        x, y = 28 - i, 10 + i
        p.rect(x - 1, y - 1, 2, 2, "R" if i < 2 else "O" if i < 10 else "W")


@app("spectacle org.kde.spectacle applets-screenshooter camera-photo")
def _(p):
    p.box(2, 9, 28, 18, "G", notch=1).box(10, 5, 11, 5, "G").rect(4, 10, 24, 1, "L").rect(3, 15, 26, 1, "M").rect(24, 12, 3, 2, "Y")
    p.disc(15, 18, 7, "K").disc(15, 18, 6, "M").disc(15, 18, 4, "D").rect(13, 15, 2, 2, "W")
    for i, k in enumerate("ROYT"):
        p.rect(4, 17 + i * 2, 3, 2, k)


@app("gwenview org.kde.gwenview")
def _(p):
    p.box(2, 4, 28, 24, "L", notch=1).box(5, 7, 22, 18, "D").disc(20, 12, 2, "Y")
    for i in range(8):
        p.rect(7 + i, 24 - i, 14 - i * 2 if i < 7 else 1, 1, "G").rect(17 + i // 2, 24 - i // 2, max(1, 9 - i), 1, "M")


@app("ark org.kde.ark utilities-file-archiver")
def _(p):
    p.box(3, 8, 26, 20, "G", notch=1).box(2, 4, 28, 8, "G", notch=1).rect(4, 5, 24, 1, "L").rect(4, 26, 24, 1, "M")
    p.box(13, 4, 6, 24, "Y").rect(14, 5, 1, 22, "W").box(11, 13, 10, 7, "L").rect(15, 15, 2, 3, "K")


@app("okular org.kde.okular")
def _(p):
    p.box(3, 5, 13, 22, "L", notch=1).box(16, 5, 13, 22, "L", notch=1).rect(15, 6, 2, 22, "K").rect(3, 27, 26, 1, "K")
    for y in range(9, 23, 3):
        p.rect(6, y, 7, 1, "M").rect(19, y, 7, 1, "M")
    p.box(22, 4, 5, 11, "R").rect(24, 13, 1, 2, "L")


@app("plasmadiscover org.kde.discover system-software-install octopi")
def _(p):    # sacola
    p.box(4, 10, 24, 19, "G", notch=1).rect(6, 11, 20, 1, "L").rect(6, 27, 20, 1, "M")
    p.rect(11, 4, 10, 2, "M").rect(10, 5, 2, 5, "M").rect(20, 5, 2, 5, "M").rect(10, 10, 2, 4, "K").rect(20, 10, 2, 4, "K")
    for i, k in enumerate("ROYT"):
        p.rect(5, 16 + i * 2, 22, 2, k)


@app("internet-web-browser web-browser")
def _(p):
    p.disc(15, 15, 13, "K").disc(15, 15, 12, "D")
    p.stamp(5, 7, "..GGGGG......|.GGGGGGG.....|GGGGGG.......|GGGG.........|.GGG.........|..GGGG.......|...GGGGG.....|...GGGGG.....|....GGG......|....GG.......|....G........".replace("|", "\n"))
    p.stamp(17, 5, "..GGG....|.GGGGG...|..GGGGG..|.GGGGGGG.|GGGGGGGG.|GGGGGGG..|.GGGGG...|..GGG....|..GG.....".replace("|", "\n")).rect(9, 5, 4, 1, "L").rect(20, 8, 3, 1, "L")


@app("help-browser system-help help-about")
def _(p):
    p.box(4, 3, 24, 26, "T", notch=1).rect(6, 4, 20, 1, "W").rect(4, 24, 24, 1, "K").rect(6, 25, 20, 3, "L")
    p.stamp(12, 7, ".WWWWWW.|WW....WW|WW....WW|.....WW.|....WW..|...WW...|...WW...|........|...WW...|...WW...".replace("|", "\n"))


@app(f"start-here start-here-kde start-here-{SLUG}")
def _(p):    # o micro do wallpaper, com as listras no gabinete
    p.box(3, 1, 26, 22, "G", notch=1).rect(5, 2, 22, 1, "L").rect(27, 3, 1, 18, "M").box(6, 4, 20, 14, "D", notch=1)
    p.stamp(9, 7, "LLLL..|L.....|L.....|L.....|L.....|LLLL..".replace("|", "\n")).rect(15, 12, 4, 1, "L")
    for i, k in enumerate("ROYT"):
        p.rect(7 + i * 3, 19, 3, 2, k)
    p.box(1, 23, 30, 8, "G", notch=1).rect(3, 24, 26, 1, "L").rect(3, 29, 26, 1, "M").rect(17, 26, 10, 2, "K").rect(4, 26, 2, 2, "R")


# ------------------------------------- programas de terceiros, no mesmo traço
@app("net.lutris.Lutris lutris")
def _(p):    # lontra atrás de um controle
    p.box(2, 5, 7, 7, "G", notch=2).box(23, 5, 7, 7, "G", notch=2).rect(4, 8, 2, 2, "M").rect(26, 8, 2, 2, "M").box(5, 2, 22, 21, "G", notch=4).rect(10, 3, 12, 1, "L")
    p.rect(10, 9, 3, 4, "K").rect(19, 9, 3, 4, "K").rect(10, 9, 1, 1, "W").rect(19, 9, 1, 1, "W")
    p.box(10, 13, 12, 8, "L", edge="L", notch=2).rect(14, 13, 4, 2, "K").rect(15, 15, 2, 2, "K").rect(13, 17, 6, 1, "K")
    p.rect(6, 15, 3, 1, "K").rect(23, 15, 3, 1, "K").rect(7, 17, 2, 1, "K").rect(23, 17, 2, 1, "K")
    p.box(3, 20, 26, 10, "M", notch=2).rect(6, 21, 20, 1, "G").rect(12, 28, 8, 3, ".").rect(12, 27, 8, 1, "K")
    p.rect(7, 24, 5, 1, "W").rect(9, 22, 1, 5, "W").rect(21, 25, 2, 2, "R").rect(24, 23, 2, 2, "Y").rect(14, 24, 4, 1, "K")


@app("mpv")
def _(p):    # televisor de tubo com antena
    p.line(15, 8, 9, 2, "M").line(16, 8, 9, 1, "M").line(16, 8, 22, 2, "M").line(15, 8, 22, 1, "M").rect(8, 1, 2, 2, "L").rect(22, 1, 2, 2, "L").outline()
    p.box(2, 8, 28, 20, "G", notch=1).rect(4, 9, 24, 1, "L").rect(4, 26, 24, 1, "M").rect(28, 10, 1, 16, "M")
    p.box(4, 11, 18, 14, "D", notch=2).box(24, 12, 4, 4, "Y").box(24, 17, 4, 4, "L").rect(24, 22, 4, 1, "K").rect(24, 24, 4, 1, "K")
    for i in range(5):
        p.rect(10 + i * 2 - i, 14 + i, 1, 9 - i * 2, "L").rect(10, 14 + i, i + 1, 1, "L").rect(10, 22 - i, i + 1, 1, "L")
    p.box(6, 28, 5, 2, "K").box(21, 28, 5, 2, "K")


@app("haruna org.kde.haruna")
def _(p):    # rolo de filme
    p.box(15, 23, 16, 7, "M")
    for x in range(17, 30, 3):
        p.rect(x, 28, 1, 1, "L")
    p.disc(14, 15, 13.4, "K").disc(14, 15, 12.4, "G").rect(10, 3, 9, 1, "L").rect(10, 27, 9, 1, "M")
    for x, y in ((14, 7), (6.5, 12.5), (21.5, 12.5), (9.5, 21.5), (18.5, 21.5)):
        p.disc(x, y, 3.3, "K").disc(x, y, 2.4, "D")
    p.disc(14, 15, 4.3, "K").disc(14, 15, 3.4, "L").stamp(13, 13, "R..|RR.|RRR|RR.|R..".replace("|", "\n"))


@app("computer computer-laptop video-display", DEVICES)
def _(p):
    screen(p).stamp(8, 9, "LLLLL.LL|........|LLL.LLLL|........|LL......".replace("|", "\n"))


@app("drive-harddisk drive-harddisk-root drive-harddisk-system drive-harddisk-solidstate drive-multidisk", DEVICES)
def _(p):
    p.box(2, 8, 28, 17, "G", notch=1).rect(4, 9, 24, 1, "L").rect(4, 23, 24, 1, "M").box(5, 12, 16, 7, "D").rect(7, 15, 12, 1, "M")
    p.rect(24, 13, 3, 2, "R").box(23, 17, 5, 3, "L").box(5, 25, 4, 2, "K").box(23, 25, 4, 2, "K")


@app("media-floppy drive-removable-media drive-removable-media-usb media-removable media-flash", DEVICES)
def _(p):    # disquete
    p.box(3, 3, 26, 26, "M", notch=1).rect(5, 4, 22, 1, "G").box(9, 3, 14, 10, "L").rect(18, 5, 3, 6, "K")
    p.box(6, 16, 20, 13, "L").rect(9, 19, 14, 1, "M").rect(9, 21, 9, 1, "M")
    for i, k in enumerate("ROYT"):
        p.rect(7, 23 + i, 18, 1, k)


@app("media-optical drive-optical media-optical-audio", DEVICES)
def _(p):
    p.disc(15, 15, 13, "K").disc(15, 15, 12, "L").disc(15, 15, 11, "G").disc(15, 15, 4, "L").disc(15, 15, 2, "K")
    for i, k in enumerate("ROYT"):
        p.line(18 + i, 12, 22 + i, 6 + i, k)


@app("media-tape audio-x-generic", DEVICES)
def _(p):    # fita cassete
    p.box(1, 6, 30, 20, "M", notch=1).rect(3, 7, 26, 1, "G").box(4, 9, 24, 11, "L")
    for i, k in enumerate("ROYT"):
        p.rect(5, 10 + i, 22, 1, k)
    p.rect(8, 14, 16, 5, "K").rect(10, 15, 3, 3, "W").rect(19, 15, 3, 3, "W").rect(11, 16, 1, 1, "K").rect(20, 16, 1, 1, "K").box(9, 21, 14, 5, "G")


# Desenhos importados de imagens por tools/importar-icone.py. Substituem os de cima, com todos os seus nomes.
IMPORTED = {
    "firefox": "firefox-esr org.mozilla.firefox", "qbittorrent": "org.qbittorrent.qBittorrent", "steam": "com.valvesoftware.Steam",
    "vscode": "com.visualstudio.code.oss com.visualstudio.code visual-studio-code code-oss code vscodium",
    "google-chrome": "google-chrome-stable google-chrome-beta google-chrome-unstable com.google.Chrome",
    "discord": "discord-canary discord-ptb com.discordapp.Discord", "spotify": "spotify-client com.spotify.Client",
    "github": "github-desktop io.github.shiftkey.Desktop", "linux": "tux", "windows": "distributor-logo-windows",
    "kdeconnect": "org.kde.kdeconnect.app org.kde.kdeconnect", "kwalletmanager": "kwalletmanager2 org.kde.kwalletmanager",
    "partitionmanager": "org.kde.partitionmanager gparted", "goverlay": "io.github.benjamimgois.goverlay",
    "faugus-launcher": "io.github.Faugus.faugus-launcher", "vim": "gvim", "kate": "org.kde.kate",
    "pavucontrol": "org.pulseaudio.pavucontrol multimedia-volume-control kmix org.kde.kmix",
    "cachyos": "org.cachyos.hello distributor-logo-cachyos",
    "chromium": "chromium-browser org.chromium.Chromium", "com.heroicgameslauncher.hgl": "heroic", "org.gnome.Meld": "meld", "cachy-update-blue": "cachy-update",
}
for file in sorted((ROOT / "gen/arte").glob("*.txt")):
    drawing = grid(file.read_text())
    for table in (APPS, DEVICES):
        same = [n for n, p in table.items() if p is table.get(file.stem)]
        if same or table is APPS and file.stem not in DEVICES:
            for name in {file.stem, *same, *IMPORTED.get(file.stem, "").split()}:
                table[name] = Px(drawing.shape[1], drawing.shape[0]).stamp(0, 0, drawing)


# Tipos de arquivo: a folha grande vem de gen/arte/arquivos; a pequena (16 e 22 px) é desenhada aqui, com um símbolo de 9 px de largura.
tar = " ".join(f"application-x-{k}-compressed-tar" for k in "brotli bzip bzip1 bzip2 bzip3 lrzip lz4 lzip lzma rzip xz zstd".split())
FILES = {   # nome: (símbolo pequeno, nomes MIME com '-' no lugar da '/')
    "text": ("DDDDDD...|.........|DDDDDDDDD|.........|DDDDD....|.........|DDDDDDDD.",
             "text-plain text-x-generic text-x-log text-x-readme text-x-copying text-x-authors text-x-credits text-x-changelog text-x-install"),
    "csv": ("KKKKKKKKK|KGKGGGKGK|KKKKKKKKK|K.K...K.K|KKKKKKKKK|K.K...K.K|KKKKKKKKK",
            "text-csv text-csv-schema text-tab-separated-values"),
    "json": ("..DD.DD..|.DD...DD.|.DD...DD.|DD.....DD|.DD...DD.|.DD...DD.|..DD.DD..",
             "application-json application-json5 application-ld+json application-schema+json application-geo+json application-har+json "
             "application-jrd+json application-json-patch+json application-spdx+json application-vnd.cyclonedx+json"),
    "python": ("..DDDD...|..DLDD...|.....D...|DDDDDDOOO|DDDOOOOOO|DD.O.....|...OOLO..|...OOOO..",
               "text-x-python text-x-python2 text-x-python3 application-x-python-bytecode"),
    "shell": ("KKKKKKKKK|KGKKKKKKK|KKGKKKKKK|KKKGKKKKK|KKGKKKKKK|KGKKGGGKK|KKKKKKKKK",
              "text-x-shellscript application-x-shellscript text-x-script application-x-executable-script application-x-fishscript application-x-powershell"),
    "terraform": ("MM.......|MM.DDD.MM|MM.DDD.MM|...DDD.MM|.........|...DDD...|...DDD...|...DDD...",
                  "text-x-terraform application-x-terraform"),
    "toml": ("DD.....DD|D..KKK..D|D...K...D|D...K...D|D...K...D|D...K...D|DD.....DD", "application-toml text-x-toml"),
    "yaml": ("OO.DDDDDD|.........|.OO.DDDDD|.........|..OO.DDDD|.........|..OO.DDDD",
             "application-yaml application-x-yaml text-yaml text-x-yaml application-raml+yaml application-buildstream+yaml"),
    "archive": ("..DD.....|...DD....|..DD.....|...DD....|..DD.....|.KKKK....|.KYYK....|.KYYK....|.KKKK....|...DD....|..DD.....|...DD....|..DD.....|...DD....|..DD.....",
                "package-x-generic application-zip application-gzip application-x-gzip application-zstd application-zlib application-vnd.rar "
                "application-x-rar application-x-7z-compressed application-x-tar application-x-tarz application-x-tzo application-x-ustar "
                "application-x-compressed-tar application-x-xz application-x-lz4 application-x-lzip application-x-lrzip application-x-lzma "
                "application-x-lzop application-x-lha application-x-bzip application-x-bzip1 application-x-bzip2 application-vnd.bzip3 "
                "application-x-brotli application-x-compress application-x-cpio application-x-archive application-x-ar application-x-arj "
                f"application-x-arc application-x-ace application-x-zoo application-x-rzip application-vnd.ms-cab-compressed {tar}"),
}
# O Linux não conhece o Terraform: sem este cadastro, um .tf é tratado como texto comum. Continua abrindo nos editores de texto.
TERRAFORM = """<?xml version="1.0" encoding="UTF-8"?>
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="text/x-terraform">
    <comment>Terraform configuration</comment>
    <comment xml:lang="pt_BR">Configuração do Terraform</comment>
    <sub-class-of type="text/plain"/>
    <glob pattern="*.tf"/>
    <glob pattern="*.tfvars"/>
    <glob pattern=".terraform.lock.hcl"/>
  </mime-type>
</mime-info>
"""


def sheet(symbol, px):
    """Folha de 16px com o canto dobrado, centrada em px."""
    p = Px(px)
    x = y = (px - 16) // 2
    p.rect(x + 2, y, 12, 16, "L").rect(x + 2, y + 15, 12, 1, "G").rect(x + 13, y + 4, 1, 11, "M")
    p.rect(x + 11, y, 3, 3, ".").rect(x + 11, y, 1, 3, "G").rect(x + 12, y + 1, 1, 2, "G").rect(x + 13, y + 2, 1, 1, "G")
    p.rect(x + 10, y, 1, 4, "D").rect(x + 10, y + 3, 4, 1, "D")
    return p.stamp(x + 3, y + (0 if symbol.count("|") > 9 else 5), symbol.replace("|", "\n"))   # o zíper vai de ponta a ponta


def trash(full):
    p = Px(32)
    if full:
        p.box(9, 2, 8, 9, "L").rect(11, 5, 4, 1, "M").box(15, 4, 8, 7, "W").rect(17, 6, 4, 1, "M")
    else:
        p.box(12, 4, 8, 4, "G")
    p.box(6, 10, 20, 20, "G", notch=1).rect(24, 12, 1, 16, "M").rect(7, 28, 18, 1, "M")
    p.box(4, 7, 24, 5, "G", notch=1).rect(6, 8, 20, 1, "L")
    for x in (10, 15, 20):
        p.rect(x, 14, 2, 12, "K")
    return p


def small(symbol, px):
    """Símbolo de 16px centrado, na cor do texto do esquema ativo."""
    pad = (px - 16) // 2
    d = path(np.pad(S[symbol], pad))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 {px} {px}" shape-rendering="crispEdges"><defs>'
            f'<style type="text/css" id="current-color-scheme">.ColorScheme-Text{{color:{C["text"]}}}</style></defs>'
            f'<path class="ColorScheme-Text" d="{d}" fill="currentColor"/></svg>\n')


def build():
    base = f"icons/{ICONS}"
    for symbol, names in PLACES.items():
        art = folder(symbol).svg(64)
        for name in names.split():
            write(f"{base}/places/scalable/{name}.svg", art)
            for px in (16, 22):
                write(f"{base}/places/{px}/{name}.svg", small(symbol, px))
                write(f"{base}/places/{px}/{name}-symbolic.svg", small(symbol, px))
    write(f"{base}/places/scalable/folder-open.svg", folder("folder", opened=True).svg(64))
    for name, full in (("user-trash", False), ("user-trash-full", True)):
        write(f"{base}/places/scalable/{name}.svg", trash(full).svg(64))
        for px in (16, 22):
            for tail in ("", "-symbolic"):
                write(f"{base}/places/{px}/{name}{tail}.svg", small("trash-full" if full else "trash", px))
    for px in (16, 22):
        write(f"{base}/places/{px}/folder-open.svg", small("folder", px))
    for kind, table in (("apps", APPS), ("devices", DEVICES)):
        for name, p in table.items():
            write(f"{base}/{kind}/scalable/{name}.svg", p.svg(64))
    for kind, (symbol, names) in FILES.items():
        art = (ROOT / f"gen/arte/arquivos/{kind}.txt").read_text()
        for name in names.split():
            write(f"{base}/mimetypes/scalable/{name}.svg", Px(32).stamp(0, 0, art).svg(64))
            for px in (16, 22):
                write(f"{base}/mimetypes/{px}/{name}.svg", sheet(symbol, px).svg())
    write("mime/packages/cos-retro-80-terraform.xml", TERRAFORM)
    for kind, table in (("apps", APP_SYMBOLS), ("devices", DEVICE_SYMBOLS)):
        for symbol, names in table.items():
            for name in names.split():
                for px in (16, 22):
                    for tail in ("", "-symbolic"):
                        write(f"{base}/{kind}/{px}/{name}{tail}.svg", small(symbol, px))
    fixed = lambda px, context="Places": dict(Context=context, Size=px, Type="Fixed")
    scal = lambda context, low: dict(Context=context, Size=64, MinSize=low, MaxSize=512, Type="Scalable")
    write(f"{base}/index.theme", ini({
        "Icon Theme": dict(Name=NAME, Comment="Pixel art em fósforo verde sobre o Breeze Dark", Inherits="breeze-dark,hicolor",
                           Example="folder", FollowsColorScheme="true", DesktopDefault=64, ToolbarDefault=22, SmallDefault=16,
                           PanelDefault=48, DialogDefault=32,
                           Directories="places/16,places/22,places/scalable,apps/16,apps/22,apps/scalable,"
                                       "devices/16,devices/22,devices/scalable,mimetypes/16,mimetypes/22,mimetypes/scalable"),
        "places/16": fixed(16), "places/22": fixed(22), "places/scalable": scal("Places", 32),
        "apps/16": fixed(16, "Applications"), "apps/22": fixed(22, "Applications"),
        "devices/16": fixed(16, "Devices"), "devices/22": fixed(22, "Devices"),
        "mimetypes/16": fixed(16, "MimeTypes"), "mimetypes/22": fixed(22, "MimeTypes"),
        "apps/scalable": scal("Applications", 16), "devices/scalable": scal("Devices", 32), "mimetypes/scalable": scal("MimeTypes", 32)}))
