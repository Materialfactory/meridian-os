// A thin line between two parts of the dock
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

Item {
    readonly property color back: PlasmaCore.Theme.backgroundColor
    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    Plasmoid.toolTipMainText: ""
    Plasmoid.toolTipSubText: ""
    Layout.minimumWidth: PlasmaCore.Units.gridUnit * .8
    Layout.maximumWidth: Layout.minimumWidth
    Rectangle { anchors.centerIn: parent; width: 1; height: parent.height * .62; color: .3 * back.r + .59 * back.g + .11 * back.b < .5 ? "#a9c6ff" : "#1b2b52"; opacity: .28 }
}
