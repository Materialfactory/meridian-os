// The narrow strip at the end of the bar: shows the desktop
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.kwindowsystem 1.0
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

Item {
    readonly property bool glass: PlasmaCore.Theme.themeName === "Meridian7"
    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    Plasmoid.constraintHints: PlasmaCore.Types.CanFillArea
    Plasmoid.toolTipMainText: "Show desktop"
    Plasmoid.toolTipSubText: ""
    Layout.minimumWidth: (glass ? 14 : 8) * PlasmaCore.Units.gridUnit / 18
    Layout.maximumWidth: Layout.minimumWidth
    KWindowSystem { id: windows }
    Rectangle {
        anchors.fill: parent
        visible: parent.glass
        border { width: 1; color: "#a00a1a26" }
        gradient: Gradient { GradientStop { position: 0; color: m.containsMouse ? "#c0ffffff" : "#58ffffff" } GradientStop { position: 1; color: m.containsMouse ? "#60ffffff" : "#18ffffff" } }
        Rectangle { anchors { fill: parent; margins: 1 } color: "transparent"; border { width: 1; color: "#50ffffff" } }
    }
    Rectangle { visible: !parent.glass && m.containsMouse; width: 1; height: parent.height * .4; anchors.centerIn: parent; color: "#808080" }
    MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; onClicked: windows.showingDesktop = !windows.showingDesktop }
}
