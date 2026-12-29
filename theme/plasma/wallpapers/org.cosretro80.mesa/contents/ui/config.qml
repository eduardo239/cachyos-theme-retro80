import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    property alias cfg_Computer: computer.checked
    property alias cfg_Steam: steam.checked

    QQC2.CheckBox { id: computer; Kirigami.FormData.label: "Animação:"; text: "Computador" }
    QQC2.CheckBox { id: steam; text: "Vapor da caneca" }
}
