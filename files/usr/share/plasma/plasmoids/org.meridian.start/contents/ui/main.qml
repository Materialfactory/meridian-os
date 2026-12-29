// The start button; its menu is Menu<look>.qml
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

Item {
    id: root
    readonly property string look: Plasmoid.configuration.look
    readonly property real u: PlasmaCore.Units.gridUnit / (look === "ubuntu" ? 19 : 16)
    readonly property bool wide: look === "98"
    readonly property bool open: menu.item ? menu.item.visible : false
    property double closed: 0

    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    Plasmoid.constraintHints: PlasmaCore.Types.CanFillArea
    Plasmoid.toolTipMainText: look === "ubuntu" ? "Show Apps" : "Start"
    Plasmoid.toolTipSubText: ""
    readonly property int wanted: look === "7" ? 54 * u : look === "98" ? 62 * u : look === "11" ? 44 * u : 0
    Layout.minimumWidth: wanted > 0 ? wanted : -1
    Layout.maximumWidth: wanted > 0 ? wanted : -1
    Layout.minimumHeight: look === "ubuntu" ? width : -1
    Layout.maximumHeight: look === "ubuntu" ? width : -1

    onOpenChanged: if (!open) closed = Date.now()
    function toggle() {
        menu.active = true;
        if (menu.item.visible) {
            menu.item.visible = false;
        } else if (Date.now() - closed > 250) {   // the click that closed it must not open it again
            menu.item.show();
        }
    }
    Plasmoid.onActivated: toggle()

    Apps { id: apps }
    Loader {
        id: menu
        active: false
        source: "Menu" + ({"7": "7", "98": "98", "11": "11", "ubuntu": "Ubuntu"}[root.look] || "7") + ".qml"
    }

    Rectangle {   // hover and pressed, for the flat buttons
        visible: root.look === "11" || root.look === "ubuntu"
        anchors.centerIn: parent
        width: Math.min(parent.width, parent.height) - 6 * root.u
        height: width
        radius: root.look === "11" ? 5 * root.u : 12 * root.u
        color: root.look === "11" ? "#ffffff" : "#ffffff"
        opacity: (mouse.containsMouse || root.open) ? (root.look === "11" ? 0.75 : 0.14) : 0
    }
    Image {
        anchors.centerIn: parent
        readonly property string base: "file:///usr/share/meridian/themes/"
        source: root.look === "98" ? base + (root.open || mouse.pressed ? "start98-down.png" : "start98.png")
              : root.look === "7" ? base + (root.open || mouse.pressed ? "orb-down.png" : mouse.containsMouse ? "orb-hot.png" : "orb.png")
              : root.look === "11" ? base + "start11.png" : base + "startubuntu.png"
        height: root.look === "98" ? 22 * root.u : root.look === "7" ? Math.min(parent.height, 40 * root.u) : root.look === "11" ? 26 * root.u : Math.min(parent.width, parent.height) * 0.62
        fillMode: Image.PreserveAspectFit
        smooth: root.look !== "98"
        mipmap: root.look !== "98"
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        onPressed: root.toggle()
        Accessible.role: Accessible.Button
        Accessible.name: "Start"
        Accessible.onPressAction: root.toggle()
    }
}
