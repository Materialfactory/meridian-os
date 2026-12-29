// The menu under the wave in the menu bar
import QtQuick 2.15

Popup {
    id: menu
    readonly property real u: root.u
    left: screen.x + 8 * u
    top: screen.y + root.height + 2 * u
    function start(a) { visible = false; apps.go(a); }
    mainItem: Rectangle {
        id: box
        width: 252 * menu.u
        height: rows.height + 10 * menu.u
        radius: 7 * menu.u
        color: "#f8f1f3f6"
        border { width: 1; color: "#a8adb4" }
        focus: true
        Keys.onEscapePressed: menu.visible = false
        Column {
            id: rows
            x: 5 * menu.u; y: x; width: parent.width - 2 * x
            Repeater {
                model: [{name: "About Meridian OS", id: "meridian-about"}, {}, {name: "System Settings...", id: "systemsettings"}, {name: "Store...", id: "org.kde.discover"}, {name: "Meridian Mixer...", id: "meridian-mixer"}, {},
                        {name: "Force Quit...", id: "org.kde.plasma-systemmonitor"}, {}, {name: "Sleep", act: "sleep"}, {name: "Restart...", act: "restart"}, {name: "Shut Down...", act: "off"}, {},
                        {name: "Lock Screen", act: "lock"}, {name: "Log Out " + apps.userName + "...", act: "out"}]
                Rectangle {
                    width: rows.width; height: (modelData.name ? 24 : 11) * menu.u; radius: 4 * menu.u
                    color: at.containsMouse && modelData.name ? "#0a7aff" : "transparent"
                    Rectangle { visible: !modelData.name; x: 9 * menu.u; width: parent.width - 2 * x; height: 1; anchors.verticalCenter: parent.verticalCenter; color: "#d2d5da" }
                    Text { x: 11 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.name || ""; color: at.containsMouse ? "#ffffff" : "#1c1c1e"; font { family: "Inter"; pixelSize: 13 * menu.u } renderType: Text.NativeRendering }
                    MouseArea { id: at; anchors.fill: parent; hoverEnabled: true; enabled: !!modelData.name; onClicked: menu.start(modelData) }
                }
            }
        }
    }
}
