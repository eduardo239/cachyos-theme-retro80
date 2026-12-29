import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    accentColor: "#6bd968"

    Scene {
        anchors.fill: parent
        computer: root.configuration.Computer
        steam: root.configuration.Steam
    }
}
