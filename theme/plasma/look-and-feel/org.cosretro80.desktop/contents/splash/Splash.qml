import QtQuick

// Autoteste de um micro de 8 bits: cada etapa do login escreve mais uma linha.
Rectangle {
    id: root
    color: "#08110b"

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
                model: ["#ff7361", "#ff9d4d", "#ffd35c", "#6bd968", "#4fc4b8"]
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
                color: index === 0 ? "#9bf08f" : "#6bd968"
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
                    color: root.stage * 2 > index ? "#6bd968" : "#1a3822"
                }
            }
        }
        Item { width: 1; height: 4 * root.px }
        Rectangle {   // cursor
            width: 8 * root.px; height: 14 * root.px
            color: "#6bd968"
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
