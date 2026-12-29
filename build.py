#!/usr/bin/env python3
"""Gera o tema COS Retro 80 em ./theme.  Uso: python3 build.py [parte ...]

Partes: plasma wallpaper live cursors icons sounds apps boot (padrão: todas).
Requer rsvg-convert (librsvg), ffmpeg, python-numpy e python-pillow.
"""
import importlib
import sys

PARTS = ("plasma", "wallpaper", "live", "cursors", "icons", "sounds", "apps", "boot")

if __name__ == "__main__":
    asked = sys.argv[1:]
    if set(asked) - set(PARTS):
        sys.exit(__doc__)
    from gen import palette
    palette.check()
    for part in asked or PARTS:
        print(f"  {part}", flush=True)
        importlib.import_module(f"gen.{part}").build()
    print(f"Tema gerado em {palette.OUT}")
