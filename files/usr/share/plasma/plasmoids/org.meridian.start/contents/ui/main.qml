// The start button; its menu is Menu<look>.qml
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

Item {
    id: root
    readonly property string look: Plasmoid.configuration.look
    readonly property real u: PlasmaCore.Units.gridUnit / (mac ? 18 : look === "ubuntu" || look === "activities" ? 19 : 16)
    readonly property bool mac: ["logo", "appname", "find", "dock"].indexOf(look) >= 0
    readonly property bool wide: look === "98"
    readonly property bool open: menu.item ? menu.item.visible : false
    property double closed: 0

    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    Plasmoid.constraintHints: PlasmaCore.Types.CanFillArea
    Plasmoid.toolTipMainText: look === "ubuntu" ? "Show Apps" : look === "activities" ? "Activities" : mac ? "" : look === "search" || look === "search10" ? "Search" : "Start"
    Plasmoid.toolTipSubText: ""
    readonly property int wanted: look === "7" ? 54 * u : look === "98" ? 62 * u : look === "11" ? 44 * u : look === "home" ? 48 * u :  look === "activities" ? 56 * u : look === "search" ? 206 * u : look === "10" ? 48 * u : look === "search10" ? 344 * u : look === "logo" ? 40 * u : look === "find" ? 32 * u : look === "appname" || look === "dock" ? (own.item ? own.item.implicitWidth : 40 * u) : 0
    Layout.minimumWidth: wanted > 0 ? wanted : -1
    Layout.maximumWidth: wanted > 0 ? wanted : -1
    Layout.minimumHeight: look === "ubuntu" ? width : -1
    Layout.maximumHeight: look === "ubuntu" ? width : -1

    onOpenChanged: if (!open) closed = Date.now()
    function toggle() {
        if (look === "find") { apps.run("qdbus org.kde.krunner /App org.kde.krunner.App.toggleDisplay"); return; }
        if (look === "appname") return;
        apps.wanted = true;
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
        source: "Menu" + ({"home": "Home", "peaks": "Peaks", "7": "7", "98": "98", "11": "11", "ubuntu": "Ubuntu", "activities": "Ubuntu", "search": "11", "10": "10", "search10": "10", "logo": "Logo", "dock": "Launchpad"}[root.look] || "7") + ".qml"
    }

    Loader { id: own; anchors.fill: parent; source: root.look === "dock" ? "Dock.qml" : root.look === "appname" ? "AppName.qml" : "" }
    Rectangle { visible: root.look === "logo" || root.look === "find"; anchors { fill: parent; margins: 2 * root.u } radius: 5 * root.u; color: "#000000"; opacity: root.open || mouse.pressed ? .14 : 0 }
    Canvas { visible: root.look === "find"; anchors.centerIn: parent; width: 16 * root.u; height: width; onPaint: { var c = getContext("2d"), k = width / 16; c.scale(k, k); c.strokeStyle = "#1c1c1e"; c.lineWidth = 1.7; c.lineCap = "round"; c.beginPath(); c.arc(6.8, 6.8, 5, 0, 7); c.stroke(); c.beginPath(); c.moveTo(10.6, 10.6); c.lineTo(14.6, 14.6); c.stroke(); } }
    Rectangle {   // hover and pressed, for the flat buttons
        visible: root.look === "11" || root.look === "ubuntu"
        anchors.centerIn: parent
        width: Math.min(parent.width, parent.height) - 6 * root.u
        height: width
        radius: root.look === "11" ? 5 * root.u : 12 * root.u
        color: root.look === "11" ? "#ffffff" : "#ffffff"
        opacity: (mouse.containsMouse || root.open) ? (root.look === "11" ? 0.75 : 0.14) : 0
    }
    Rectangle {   // the search field in the bar
        visible: root.look === "search"
        anchors.centerIn: parent
        width: 198 * root.u; height: 32 * root.u; radius: height / 2
        color: mouse.containsMouse || root.open ? "#ffffff" : "#f9fbfe"
        border { width: 1; color: "#d3dae4" }
        Canvas { x: 12 * root.u; anchors.verticalCenter: parent.verticalCenter; width: 15 * root.u; height: width; onPaint: { var c = getContext("2d"), k = width / 15; c.scale(k, k); c.strokeStyle = "#1b1b1b"; c.lineWidth = 1.5; c.beginPath(); c.arc(6, 6, 4.6, 0, 7); c.stroke(); c.beginPath(); c.moveTo(9.4, 9.4); c.lineTo(14, 14); c.stroke(); } }
        Text { x: 36 * root.u; anchors.verticalCenter: parent.verticalCenter; text: "Search"; color: "#51565e"; font { family: "Meridian UI"; pixelSize: 14 * root.u } renderType: Text.NativeRendering }
    }
    Rectangle {   // square: the whole height of the bar
        visible: root.look === "10"
        anchors.fill: parent
        color: "#ffffff"
        opacity: root.open || mouse.pressed ? .2 : mouse.containsMouse ? .11 : 0
    }
    Rectangle {
        visible: root.look === "search10"
        anchors.fill: parent
        color: root.open || mouse.containsMouse ? "#ffffff" : "#f0f0f0"
        border { width: 1; color: root.open ? "#0078d7" : "#c8c8c8" }
        Canvas { x: 13 * root.u; anchors.verticalCenter: parent.verticalCenter; width: 16 * root.u; height: width; onPaint: { var c = getContext("2d"), k = width / 16; c.scale(k, k); c.strokeStyle = "#1b1b1b"; c.lineWidth = 1.4; c.beginPath(); c.arc(10, 6, 4.8, 0, 7); c.stroke(); c.beginPath(); c.moveTo(6.5, 9.5); c.lineTo(1, 15); c.stroke(); } }
        Text { x: 42 * root.u; anchors.verticalCenter: parent.verticalCenter; text: "Type here to search"; color: "#4c4c4c"; font { family: "Meridian UI"; pixelSize: 15 * root.u } renderType: Text.NativeRendering }
    }
    readonly property color back: PlasmaCore.Theme.backgroundColor
    readonly property bool dark: .3 * back.r + .59 * back.g + .11 * back.b < .5
    readonly property bool glass: GraphicsInfo.api !== GraphicsInfo.Software   // blurring needs working 3D graphics
    Rectangle {   // a tile that lights up
        visible: root.look === "home"
        anchors.centerIn: parent
        width: Math.min(parent.width, parent.height) - 6 * root.u; height: width; radius: 12 * root.u
        color: root.dark ? "#ffffff" : "#1b2b52"
        opacity: root.open || mouse.pressed ? .16 : mouse.containsMouse ? .1 : 0
    }
    PlasmaCore.IconItem { visible: root.look === "home"; anchors.centerIn: parent; width: Math.min(parent.width, parent.height) - 16 * root.u; height: width; usesPlasmaTheme: false; source: "meridian-start-m" }
    Rectangle {   // 3.0: a dark tile with the M (or the mountains) on it, which glows while the menu is open
        id: tile
        visible: root.look === "peaks"
        anchors.centerIn: parent
        width: Math.min(parent.width, parent.height) - 5 * root.u; height: width; radius: width * .3
        gradient: Gradient { GradientStop { position: 0; color: mouse.containsMouse ? "#2a4ca3" : "#1d3a86" } GradientStop { position: 1; color: mouse.containsMouse ? "#12265a" : "#0b1838" } }
        border { width: root.open ? 2 : 1; color: root.open ? "#a8d0ff" : "#55a0c3ff" }
        Rectangle { visible: root.open; z: -1; anchors { fill: parent; margins: -3 * root.u } radius: tile.radius + 3 * root.u; color: "#4f97ff"; opacity: .35 }
        PlasmaCore.IconItem { anchors.centerIn: parent; width: parent.width * (Plasmoid.configuration.mark === "peaks" ? .82 : .68); height: width; roundToIconSize: false; usesPlasmaTheme: false; source: "/usr/share/icons/MeridianDark/apps/scalable/meridian-start" + (Plasmoid.configuration.mark === "peaks" ? "-peaks.svg" : ".svg"); scale: mouse.pressed ? .92 : 1 }
    }
    Row {   // the workspace shown as a pill, the next one as a dot
        visible: root.look === "activities"
        anchors.centerIn: parent
        spacing: 6 * root.u
        Rectangle { width: 28 * root.u; height: 8 * root.u; radius: height / 2; color: "#ffffff" }
        Rectangle { width: 8 * root.u; height: width; radius: width / 2; color: "#9a9a9a" }
    }
    Image {
        visible: root.look !== "home" && root.look !== "peaks" && root.look !== "activities" && root.look.indexOf("search") !== 0 && (!root.mac || root.look === "logo")
        anchors.centerIn: parent
        readonly property string base: "file:///usr/share/meridian/themes/"
        source: root.look === "98" ? base + (root.open || mouse.pressed ? "start98-down.png" : "start98.png")
              : root.look === "7" ? base + (root.open || mouse.pressed ? "orb-down.png" : mouse.containsMouse ? "orb-hot.png" : "orb.png")
              : root.look === "logo" ? base + "startmac.png" : root.look === "11" || root.look === "10" ? base + "start" + root.look + ".png" : base + "startubuntu.png"
        height: root.look === "98" ? 22 * root.u : root.look === "7" ? Math.min(parent.height, 40 * root.u) : root.look === "11" ? 30 * root.u : root.look === "10" ? 26 * root.u : root.look === "logo" ? 21 * root.u : Math.min(parent.width, parent.height) * 0.62
        fillMode: Image.PreserveAspectFit
        smooth: root.look !== "98"
        mipmap: root.look !== "98"
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        enabled: root.look !== "dock" && root.look !== "appname"
        visible: enabled
        onPressed: root.toggle()
        Accessible.role: Accessible.Button
        Accessible.name: "Start"
        Accessible.onPressAction: root.toggle()
    }
}
