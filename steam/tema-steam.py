#!/usr/bin/env python3
"""Pinta a interface do Steam com as cores e a fonte do COS Retro 80.

Uso: steam/tema-steam.py              aplica (ou reaplica, depois de uma atualização do Steam)
     steam/tema-steam.py --remove     devolve os arquivos originais
     steam/tema-steam.py --saida DIR  só grava o resultado em DIR, sem tocar no Steam

Feche o Steam antes. Muda apenas os CSS de steamui/css: nenhum programa do Steam é alterado. O Steam confere o tamanho
desses arquivos ao abrir, por isso cada um sai com o mesmo tamanho que entrou. Os originais ficam guardados em
~/.local/share/cos-retro-80/steam. A loja e a comunidade são páginas da internet e continuam com as cores normais.
"""
import colorsys
import hashlib
import json
import os
import re
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gen.palette import C, channels

DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
STEAM = Path(os.environ.get("STEAM_DIR") or DATA / "Steam")
SAVED = DATA / "cos-retro-80/steam"
INDEX = SAVED / "aplicados.json"
FONT = "Share Tech Mono"


def lum(rgb):
    v = [x / 255 for x in rgb]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


RAMP = sorted((lum(channels(c)), channels(c)) for c in (
    C["ink"], C["view"], C["window"], C["button"], C["button_alt"], C["select"], C["focus"], "#4f9455", C["muted"], C["text"], C["soft"], C["on_select"]))
STEPS = [step for step, _ in RAMP]


def ramp(light):
    """Tom de fósforo com a mesma luminosidade: mantém o contraste que o Steam já tinha."""
    i = bisect_right(STEPS, light)
    if i in (0, len(RAMP)):
        return RAMP[min(i, len(RAMP) - 1)][1]
    (a, low), (b, high) = RAMP[i - 1], RAMP[i]
    t = (light - a) / (b - a)
    return tuple(round(x + (y - x) * t) for x, y in zip(low, high))


def tint(color, light):
    """A cor da paleta, clareada ou escurecida até a luminosidade pedida."""
    base = channels(color)
    end = (0, 0, 0) if light < lum(base) else (255, 255, 255)
    low, high = 0., 1.
    for _ in range(12):
        t = (low + high) / 2
        now = lum([x + (y - x) * t for x, y in zip(base, end)])
        low, high = (t, high) if (now > light) == (end[0] == 0) else (low, t)
    return tuple(round(x + (y - x) * low) for x, y in zip(base, end))


def recolor(rgb, prop, pair=None):
    """pair é a luminosidade da outra metade do par texto/fundo, quando a regra define as duas."""
    hue, sat, value = colorsys.rgb_to_hsv(*(x / 255 for x in rgb))
    hue, light = hue * 360, lum(rgb)
    if sat < .3 or value < .16 or sat < .5 and value < .45:
        return ramp(light * .75 if light < .08 else light)      # cinzas e azuis-acinzentados
    ground = "background" in prop or "-bg" in prop
    if hue < 22 or hue >= 335:
        return tint(C["red"], light)
    if hue < 42:
        return tint(C["orange"], light)
    if hue < 66:
        return tint(C["yellow"], light)
    if not ground and (172 <= hue < 200 or hue >= 265):
        return tint(C["teal"], light)                            # "disponível" na lista de amigos, promoções
    # destaques: escuros quando são fundo, porque o texto por cima é claro
    if ground and pair is not None and pair < .13:
        return tint(C["brand"], light)                           # texto escuro: o fundo continua claro
    if not ground and pair is not None and pair > .4:
        return ramp(min(light, .12))                             # texto colorido sobre fundo claro
    if ground:
        return ramp(min(light, lum(channels(C["focus"]))))
    return ramp(light) if light < .15 else tint(C["brand"], max(light, lum(channels(C["brand"]))))


NUM = r"\s*(-?[\d.]+)(?:deg)?"
COLOR = re.compile(
    r"#(?P<hex>[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])"
    rf"|(?P<fn>rgb|hsl)a?\({NUM}\s*,{NUM}%?\s*,{NUM}%?\s*(?:,\s*([\d.]+)(%?)\s*)?\)")
STRING = r'"[^"]*"|\'[^\']*\'|url\([^)"\']*\)'
DECLARATION = re.compile(rf"(?<=[{{;])(\s*)([\w-]+)(\s*:)((?:{STRING}|[^;{{}}\"'])*)(?=[;}}])")
OPEN = re.compile(rf"(rgba?\()\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(?=var\()")    # rgba(1, 2, 3, var(--opacidade))
PARTS = re.compile(rf"({STRING})")


def parse(match):
    """Cor do CSS -> ((r, g, b), opacidade em hexadecimal ou vazio)."""
    alpha = ""
    if match["hex"]:
        digits = match["hex"]
        if len(digits) < 6:
            digits = "".join(d * 2 for d in digits)
        rgb, alpha = tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4)), digits[6:]
    else:
        a, b, c = (float(match[i]) for i in (3, 4, 5))
        rgb = (a, b, c) if match["fn"] == "rgb" else tuple(255 * x for x in colorsys.hls_to_rgb(a % 360 / 360, c / 100, b / 100))
        rgb = tuple(min(255, max(0, round(x))) for x in rgb)
        if match[6]:
            opacity = float(match[6]) / (100 if match[7] else 1)
            alpha = f"{round(min(1, max(0, opacity)) * 255):02x}"
    return rgb, alpha


def convert(match, prop, slack, pair):
    rgb, alpha = parse(match)
    if alpha == "00":
        return "#0000"
    text = "%02x%02x%02x" % recolor(rgb, prop, pair) + ("" if alpha == "ff" else alpha)
    pairs = [int(text[i:i + 2], 16) for i in range(0, len(text), 2)]
    if max(abs(x - round(x / 17) * 17) for x in pairs) <= (slack if len(match[0]) > 5 else max(slack, 9 * (slack > 4))):
        return "#" + "".join(f"{round(x / 17):x}" for x in pairs)   # forma curta: #rgb
    return "#" + text


def partner(match, prop):
    """Luminosidade do texto (para um fundo) ou do fundo (para um texto) definido na mesma regra."""
    if prop != "color" and not prop.startswith("background"):
        return None
    css = match.string
    rule = css[css.rfind("{", 0, match.start() + 1):css.find("}", match.end())]
    other = re.search(r"[{;]\s*background(?:-color)?\s*:([^;]*)" if prop == "color" else r"[{;]\s*color\s*:([^;]*)", rule)
    color = other and COLOR.search(other[1])
    return lum(parse(color)[0]) if color else None


def declaration(match, slack):
    space, prop, colon, value = match.groups()
    if prop.startswith("--key-"):                                # temas do teclado virtual: são itens do usuário
        return match[0]
    if prop.endswith("radius"):                                  # cantos quase retos; círculos e pílulas ficam
        value = re.sub(r"(?<![\w.])(\d+)px", lambda m: "2px" if 2 < int(m[1]) <= 16 else m[0], value)
    pair = partner(match, prop)
    parts = PARTS.split(value)
    parts[::2] = [COLOR.sub(lambda m: convert(m, prop, slack, pair), OPEN.sub(lambda m: "{}{},{},{},".format(
        m[1], *recolor(tuple(int(m[i]) for i in (2, 3, 4)), prop, pair)), part)) for part in parts[::2]]
    return space + prop + colon + "".join(parts)


def fonts(match):
    block = match[0]
    if "Motiva" not in block:
        return block
    return re.sub(r"src:\s*url\((\"[^\"]*\"|[^)]*)\)\s*format\([^)]*\)", f'src:local("{FONT}")', block)


def paint(data):
    """Devolve o CSS pintado, com exatamente o mesmo número de bytes."""
    text = data.decode("utf-8", "surrogateescape")
    text = re.sub(r"@font-face\s*\{[^}]*\}", fonts, text)
    for slack in (4, 5, 6, 7, 8, 9):                             # falta espaço: arredonda mais cores para a forma curta
        done = DECLARATION.sub(lambda m: declaration(m, slack), text).encode("utf-8", "surrogateescape")
        if len(done) <= len(data):
            return done + b" " * (len(data) - len(done))
    return None


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data, like):
    """Grava de uma vez, mantendo permissões e data do arquivo."""
    info = like.stat()
    temp = path.with_name(path.name + ".cos-tmp")
    temp.write_bytes(data)
    os.chmod(temp, info.st_mode)
    os.utime(temp, ns=(info.st_atime_ns, info.st_mtime_ns))
    os.replace(temp, path)


def running():
    try:
        pid = int((Path.home() / ".steam/steam.pid").read_text())
        return "steam" in Path(f"/proc/{pid}/comm").read_text()
    except (OSError, ValueError):
        return False


def main(args):
    if args and args != ["--remove"] and (len(args) != 2 or args[0] != "--saida"):
        sys.exit(__doc__)
    css = STEAM / "steamui/css"
    if not css.is_dir():
        sys.exit(f"Não encontrei a interface do Steam em {css}. Abra o Steam uma vez ou defina STEAM_DIR.")
    applied = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    if args[:1] != ["--saida"] and running():
        sys.exit("O Steam está aberto. Feche em Steam > Sair e rode de novo.")

    if args == ["--remove"]:
        count = 0
        for name, mark in applied.items():
            file, original = css / name, SAVED / name
            if file.exists() and original.exists() and digest(file.read_bytes()) == mark:   # se o Steam já trocou, não mexe
                save(file, original.read_bytes(), original)
                count += 1
            original.unlink(missing_ok=True)
        INDEX.unlink(missing_ok=True)
        for folder in (SAVED, SAVED.parent):
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
        print(f"Steam de volta ao original ({count} arquivos).")
        return

    out = Path(args[1]) if args else None
    (out or SAVED).mkdir(parents=True, exist_ok=True)
    skipped = []
    for file in sorted(css.glob("*.css")):
        data, original = file.read_bytes(), SAVED / file.name
        ours = applied.get(file.name) == digest(data) and original.exists()
        source = original.read_bytes() if ours else data
        done = paint(source)
        if done is None:
            skipped.append(file.name)
            continue
        if out:
            (out / file.name).write_bytes(done)
            continue
        if not ours:
            save(original, data, file)
        applied[file.name] = digest(done)
        INDEX.write_text(json.dumps(applied, indent=1))          # antes da troca: dá para desfazer se parar no meio
        save(file, done, original)
    if skipped:
        print("Sem espaço para as cores, ficaram como eram:", ", ".join(skipped))
    print(f"Resultado em {out}" if out else "Steam pintado. Se uma atualização trouxer as cores antigas de volta, rode este script de novo.")


if __name__ == "__main__":
    main(sys.argv[1:])
