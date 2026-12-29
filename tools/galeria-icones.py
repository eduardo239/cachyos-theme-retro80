#!/usr/bin/env python3
"""Monta screenshots/icones.png com os ícones de aplicativos e de tipos de arquivo do tema. Rode depois de python3 build.py icons."""
import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gen.palette import C, ICONS, OUT, ROOT, SHOTS

APPS = {
    "firefox": "Firefox", "google-chrome": "Chrome", "chromium": "Chromium", "discord": "Discord", "spotify": "Spotify", "youtube": "YouTube",
    "github": "GitHub", "steam": "Steam", "lutris": "Lutris", "faugus-launcher": "Faugus", "goverlay": "GOverlay",
    "com.heroicgameslauncher.hgl": "Heroic", "wine": "Wine", "winetricks": "Winetricks",
    "vscode": "VS Code", "kate": "Kate", "kwrite": "KWrite", "vim": "Vim", "micro": "Micro", "org.gnome.Meld": "Meld", "qbittorrent": "qBittorrent",
    "mpv": "mpv", "haruna": "Haruna", "pavucontrol": "Volume", "kdeconnect": "KDE Connect", "kwalletmanager": "KWallet",
    "partitionmanager": "Partições", "cachyos": "CachyOS",
    "org.cachyos.KernelManager": "Kernel Manager", "org.cachyos.scx-manager": "SchedExt", "cachy-update-blue": "Cachy-Update",
    "btrfs-assistant": "Btrfs", "LimineSnapperSync": "Limine-Snapper", "btop": "btop",
    "linux": "Linux", "windows": "Windows", "konsole": "Konsole",
    "dolphin": "Dolphin", "systemsettings": "Configurações", "ksysguard": "Monitor", "kcalc": "KCalc", "spectacle": "Spectacle",
    "gwenview": "Gwenview", "ark": "Ark", "okular": "Okular", "plasmadiscover": "Discover", "web-browser": "Navegador",
    "help-browser": "Ajuda",
}
FILES = {
    "text-plain": "Texto", "text-csv": "CSV", "application-json": "JSON", "application-yaml": "YAML", "application-toml": "TOML",
    "text-x-python": "Python", "text-x-shellscript": "Shell", "text-x-terraform": "Terraform", "package-x-generic": "Compactado",
}
COLS, CELL, TALL, SIZE = 9, 144, 144, 96
font = ImageFont.truetype(str(ROOT / "fonts/share-tech-mono/ShareTechMono-Regular.ttf"), 16)
sheet = Image.new("RGB", (COLS * CELL, (-(-len(APPS) // COLS) + -(-len(FILES) // COLS)) * TALL + 16), "#0a120c")
draw = ImageDraw.Draw(sheet)
start = -(-len(APPS) // COLS) * COLS   # os tipos de arquivo começam numa linha nova
cells = [(i, "apps", *item) for i, item in enumerate(APPS.items())] + [(start + i, "mimetypes", *item) for i, item in enumerate(FILES.items())]
for i, kind, name, label in cells:
    svg = OUT / f"icons/{ICONS}/{kind}/scalable/{name}.svg"
    icon = Image.open(BytesIO(subprocess.run(["rsvg-convert", "-w", str(SIZE), "-h", str(SIZE), svg], check=True, capture_output=True).stdout))
    x, y = i % COLS * CELL + CELL // 2, i // COLS * TALL + 16
    sheet.paste(icon, (x - SIZE // 2, y), icon)
    draw.text((x, y + SIZE + 20), label, font=font, fill=C["soft"], anchor="ms")
sheet.save(SHOTS / "icones.png", optimize=True)
