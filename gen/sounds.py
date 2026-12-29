"""Sons do sistema, sintetizados como num chip dos anos 80: onda de pulso, triângulo e ruído."""
import subprocess

import numpy as np

from .palette import NAME, OUT, SOUND, ini, write

RATE = 48000
NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate("C Cs D Ds E F Fs G Gs A As B".split())}


def hz(name):
    return NOTE[name[:-1]] * 2 ** (int(name[-1]) - 4)


def tone(note, length, duty=.5, attack=.002, bend=0.0, wave="pulse"):
    """Uma voz do chip: volume em 16 degraus e largura de pulso variando devagar."""
    t = np.arange(int(length * RATE)) / RATE
    f = (hz(note) if isinstance(note, str) else note) * (1 + bend * np.exp(-t * 45))
    env = np.round(np.exp(-t * 4.2 / length) * 15) / 15
    if wave == "triangle":
        phase = np.cumsum(f) / RATE % 1
        out = np.round((4 * np.abs(phase - .5) - 1) * 8) / 8
    else:
        # soma de harmônicos em vez de degraus puros, para não gerar chiado
        width, phase, out = duty + .06 * np.sin(2 * np.pi * 5 * t), 2 * np.pi * np.cumsum(f) / RATE, 0
        for n in range(1, 24):
            out = out + np.sin(np.pi * n * width) / n * np.cos(n * phase) * (n * f < 9000)
    ramp = np.minimum(1, t / attack) * np.minimum(1, (length - t) / .004)
    return np.repeat((out * env * ramp)[:, None], 2, 1)


def hiss(length, rng=np.random.default_rng(77)):
    n = int(length * RATE)
    return (rng.normal(0, .35, (n, 2)) * np.exp(-np.linspace(0, 7, n))[:, None])


def mix(*parts, tail=.5):
    """parts = (início em s, volume, som). Um eco discreto lembra o alto-falante dentro do gabinete."""
    end = max(int(s * RATE) + len(a) for s, _, a in parts) + int(tail * RATE)
    out = np.zeros((end, 2))
    for s, v, a in parts:
        i = int(s * RATE)
        out[i:i + len(a)] += a * v
    for delay, gain in ((.011, .22), (.023, .12)):
        d = int(delay * RATE)
        out[d:] += out[:-d, ::-1] * gain
    out *= np.minimum(1, np.arange(end)[::-1] / (.05 * RATE))[:, None]
    return out


def seq(notes, step, length, vol=.6, **kw):
    return [(i * step, vol, tone(n, length, **kw)) for i, n in enumerate(notes)]


def drive(*starts):
    """Cabeçote do drive de disquete: estalos graves."""
    return [(t, .5, tone(70, .035, wave="triangle", bend=2)) for t in starts] + [(t, .12, hiss(.03)) for t in starts]


def library():
    tri = dict(wave="triangle")
    return {
        "desktop-login": (.50, mix(*drive(0, .09, .18, .32), *seq(["C4", "G4", "C5", "E5", "G5", "C6"], .075, .22, duty=.25)[:],
                                   (.45, .5, tone("C6", .7, .25)), (.45, .6, tone("C4", .7, **tri)), tail=.3)),
        "desktop-logout": (.48, mix(*seq(["C6", "G5", "E5", "C5"], .09, .2, duty=.25), (.36, .6, tone("C4", .5, **tri)), tail=.3)),
        "message-new-instant": (.38, mix(*seq(["E5", "B5"], .07, .16, duty=.25), tail=.15)),
        "dialog-information": (.36, mix(*seq(["G5", "C6"], .08, .18, duty=.25), tail=.15)),
        "dialog-question": (.36, mix(*seq(["C5", "E5", "D5"], .08, .16, duty=.25), tail=.15)),
        "dialog-warning": (.42, mix(*seq(["A4", "A4"], .14, .11), tail=.15)),
        "dialog-error": (.44, mix((0, .7, tone("A2", .34)), (0, .4, tone("As2", .34)), tail=.15)),
        "completion-success": (.40, mix(*seq(["C5", "E5", "G5", "C6"], .055, .14, duty=.25), (.22, .5, tone("C6", .3, .25)), tail=.2)),
        "completion-fail": (.42, mix(*seq(["E4", "Ds4", "D4", "Cs4"], .09, .14), tail=.15)),
        "device-added": (.40, mix(*drive(0, .05), *[(s + .10, v, a) for s, v, a in seq(["C5", "G5"], .06, .12, duty=.25)], tail=.15)),
        "device-removed": (.40, mix(*seq(["G5", "C5"], .06, .12, duty=.25), *drive(.14, .19), tail=.15)),
        "power-plug": (.40, mix((0, .7, tone("G4", .25, .25, bend=-.5)), tail=.15)),
        "power-unplug": (.38, mix((0, .7, tone("C4", .25, .25, bend=.8)), tail=.15)),
        "battery-low": (.44, mix(*seq(["E5", "C5", "E5", "C5"], .13, .12), tail=.15)),
        "audio-volume-change": (.26, mix((0, .7, tone("C6", .05, .25)), tail=.05)),
        "button-pressed": (.24, mix((0, .6, tone("G6", .025, .25)), tail=.05)),
        "bell": (.34, mix((0, .7, tone(800, .16)), tail=.1)),
        "trash-empty": (.42, mix((0, .9, hiss(.30)), (.02, .5, tone("C4", .30, bend=2.5)), tail=.15)),
    }


SAME = {"dialog-information": "message-attention message-highlight", "message-new-instant": "message-new-email message-sent-instant",
        "dialog-error": "dialog-error-serious dialog-error-critical outcome-failure", "completion-success": "outcome-success battery-full",
        "completion-fail": "completion-partial", "desktop-login": "service-login theme-demo", "desktop-logout": "service-logout",
        "battery-low": "battery-caution alarm-clock-elapsed", "bell": "bell-window-system", "dialog-warning": "dialog-warning-auth",
        "button-pressed": "button-pressed-modifier"}


def build():
    base = OUT / "sounds" / SOUND / "stereo"
    base.mkdir(parents=True, exist_ok=True)
    for name, (peak, audio) in library().items():
        pcm = (audio / np.abs(audio).max() * peak * 32767).astype("<i2").tobytes()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "2", "-i", "-",
                        "-c:a", "libvorbis", "-q:a", "5", "-f", "ogg", str(base / f"{name}.oga")], input=pcm, check=True)
        for alias in SAME.get(name, "").split():
            (base / f"{alias}.oga").unlink(missing_ok=True)
            (base / f"{alias}.oga").symlink_to(f"{name}.oga")
    write(f"sounds/{SOUND}/index.theme", ini({
        "Sound Theme": dict(Name=NAME, Comment="Bipes de micro de 8 bits", Inherits="ocean,freedesktop", Directories="stereo", Example="theme-demo"),
        "stereo": dict(OutputProfile="stereo")}))
