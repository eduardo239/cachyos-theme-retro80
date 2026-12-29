import QtQuick

Item {
    id: scene
    property bool computer: true
    property bool steam: true
    clip: true

    Rectangle { anchors.fill: parent; color: "#040906" }

    Item {
        id: art
        // telas largas usam a cena toda; as outras cortam as laterais (nunca o computador)
        readonly property real k: Math.max(scene.height / 270, scene.width / 640)
        width: 640; height: 270
        x: Math.round((scene.width - 640 * k) / 2)
        y: Math.round(scene.height - 270 * k)
        transform: Scale { xScale: art.k; yScale: art.k }

        Image { source: "../images/mesa.png"; y: -30; smooth: false }

        Rectangle {
            x: 359; y: 121; width: 4; height: 6; color: "#cdf9c0"
            visible: !scene.computer || blink.on
        }
        Rectangle {
            x: 455; y: 182; width: 3; height: 2; color: "#ff7361"
            visible: scene.computer && drive.on
        }
        // faixa de varredura do tubo, bem fraca
        Rectangle {
            x: 356; width: 84; height: 5; color: "#cdf9c0"; opacity: 0.05
            y: 75 + sweep.step * 3
            visible: scene.computer
        }
        Image {
            x: 219; y: 178; smooth: false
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
