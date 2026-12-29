"""Wallpaper animado: a mesma mesa, com o cursor piscando, o drive lendo e o vapor da caneca.

Nada aqui roda a 60 quadros: são trocas de poucos quadros por segundo, em áreas pequenas.
"""
import json

from .palette import AUTHOR, C, LICENSE, LIVE, NAME, VERSION, write
from .wallpaper import CURSOR, H, LED, MUG, RAMP, SCREEN, W

SCENE = """import QtQuick

Item {
    id: scene
    property bool computer: true
    property bool steam: true
    clip: true

    Rectangle { anchors.fill: parent; color: "@back@" }

    Item {
        id: art
        // telas largas usam a cena toda; as outras cortam as laterais (nunca o computador)
        readonly property real k: Math.max(scene.height / @H@, scene.width / @W@)
        width: @W@; height: @H@
        x: Math.round((scene.width - @W@ * k) / 2)
        y: Math.round(scene.height - @H@ * k)
        transform: Scale { xScale: art.k; yScale: art.k }

        Image { source: "../images/mesa.png"; smooth: false }

        Rectangle {
            x: @cx@; y: @cy@; width: @cw@; height: @ch@; color: "@lit@"
            visible: !scene.computer || blink.on
        }
        Rectangle {
            x: @lx@; y: @ly@; width: @lw@; height: @lh@; color: "@red@"
            visible: scene.computer && drive.on
        }
        // faixa de varredura do tubo, bem fraca
        Rectangle {
            x: @sx@; width: @sw@; height: 5; color: "@lit@"; opacity: 0.05
            y: @sy@ + sweep.step * 3
            visible: scene.computer
        }
        Image {
            x: @mx@; y: @my@; smooth: false
            source: "../images/vapor-" + vapor.frame + ".png"
            visible: scene.steam; opacity: 0.8
        }
    }

    Timer {
        id: blink
        property bool on: true
        interval: 530; repeat: true; running: scene.computer && scene.visible
        onTriggered: on = !on
    }
    Timer {   // o drive lê em rajadas
        id: drive
        property int tick: 0
        readonly property bool on: tick % 40 < 14 && tick % 3 !== 0
        interval: 140; repeat: true; running: scene.computer && scene.visible
        onTriggered: tick = (tick + 1) % 120
    }
    Timer {
        id: sweep
        property int step: 0
        interval: 160; repeat: true; running: scene.computer && scene.visible
        onTriggered: step = (step + 1) % 20
    }
    Timer {
        id: vapor
        property int frame: 0
        interval: 380; repeat: true; running: scene.steam && scene.visible
        onTriggered: frame = (frame + 1) % 3
    }
}
"""

MAIN = """import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    accentColor: "@brand@"

    Scene {
        anchors.fill: parent
        computer: root.configuration.Computer
        steam: root.configuration.Steam
    }
}
"""

CONFIG = """import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    property alias cfg_Computer: computer.checked
    property alias cfg_Steam: steam.checked

    QQC2.CheckBox { id: computer; Kirigami.FormData.label: "Animação:"; text: "Computador" }
    QQC2.CheckBox { id: steam; text: "Vapor da caneca" }
}
"""

SCHEMA = """<?xml version="1.0" encoding="UTF-8"?>
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0">
  <kcfgfile name=""/>
  <group name="General">
    <entry name="Computer" type="Bool"><default>true</default></entry>
    <entry name="Steam" type="Bool"><default>true</default></entry>
  </group>
</kcfg>
"""


def build():
    base = f"plasma/wallpapers/{LIVE}"
    write(f"{base}/metadata.json", json.dumps({
        "KPackageStructure": "Plasma/Wallpaper",
        "KPlugin": {"Id": LIVE, "Name": f"{NAME} — Mesa de 1984", "Description": "Mesa dos anos 80, animada",
                    "Icon": "computer", "License": LICENSE, "Version": VERSION, "Authors": [{"Name": AUTHOR}]},
        "X-KDE-ParentApp": "org.kde.plasmashell"}, indent=4, ensure_ascii=False) + "\n")
    top = 30   # os 30px de cima só existem para telas 16:10
    scene = SCENE
    values = dict(back=RAMP[0], lit=RAMP[-1], red=C["red"], W=W, H=H - top, sx=SCREEN[0] + 5, sw=SCREEN[2] - 10,
                  sy=SCREEN[1] + 3 - top, mx=MUG[0] + 5, my=MUG[1] - 15 - top)
    values.update(zip(("cx", "cy", "cw", "ch"), (CURSOR[0], CURSOR[1] - top, *CURSOR[2:])))
    values.update(zip(("lx", "ly", "lw", "lh"), (LED[0], LED[1] - top, *LED[2:])))
    for key, value in values.items():
        scene = scene.replace(f"@{key}@", str(value))
    scene = scene.replace('source: "../images/mesa.png"', f'source: "../images/mesa.png"; y: -{top}')
    for name, text in (("Scene", scene), ("main", MAIN.replace("@brand@", C["brand"])), ("config", CONFIG)):
        write(f"{base}/contents/ui/{name}.qml", text)
    write(f"{base}/contents/config/main.xml", SCHEMA)
