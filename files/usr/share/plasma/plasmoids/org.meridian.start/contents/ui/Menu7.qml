// Dark glass, a white list on the left and links on the right
import QtQuick 2.15
import org.kde.kwindowsystem 1.0
import org.kde.plasma.core 2.0 as PlasmaCore

Popup {
    id: menu
    readonly property real u: root.u
    readonly property int over: 27 * u   // how far the picture stands out above
    readonly property string face: "Meridian UI"
    property string hot: ""              // icon of the link under the mouse
    property var openGroups: ({})
    left: screen.x
    top: screen.y + screen.height - root.height - box.height
    onOpened: { box.all = false; box.more = false; search.text = ""; openGroups = {}; list.currentIndex = -1; search.forceActiveFocus(); }
    function start(a) { visible = false; apps.go(a); }

    readonly property var pinned: ["meridian-mixer", "meridian-media", "org.kde.kcalc", "org.kde.kwrite", "org.kde.spectacle", "org.kde.kolourpaint", "org.kde.konsole", "org.kde.gwenview", "org.kde.okular", "org.kde.discover", "org.kde.plasma-systemmonitor"]
    function tree() {
        var out = [];
        apps.group("/").forEach(function (g) {
            out.push(g);
            if (g.path && openGroups[g.path]) apps.group(g.path).forEach(function (a) { if (a.id) { a.deep = 1; out.push(a); } });
        });
        return out;
    }

    mainItem: Item {
        id: box
        property bool all: false
        property bool more: false
        width: 446 * menu.u
        height: 516 * menu.u + menu.over
        focus: true

        Rectangle {   // the glass
            anchors { fill: parent; topMargin: menu.over }
            radius: 6 * menu.u
            border { width: 1; color: "#0a1722" }
            gradient: Gradient {
                GradientStop { position: 0; color: "#e81c3d57" }
                GradientStop { position: .25; color: "#e8325069" }
                GradientStop { position: .6; color: "#e2234a68" }
                GradientStop { position: 1; color: "#e24f86a8" }
            }
            Rectangle { anchors { fill: parent; margins: 1 } radius: 5 * menu.u; color: "transparent"; border { width: 1; color: "#59ffffff" } }
            Item {   // light falling across it
                anchors { fill: parent; margins: 2 }
                clip: true
                Repeater {
                    model: [[300, 60, .09], [380, 26, .07], [150, 40, .05]]
                    Rectangle { x: modelData[0] * menu.u; y: -80 * menu.u; width: modelData[1] * menu.u; height: 760 * menu.u; rotation: 24; color: "#fff"; opacity: modelData[2]; antialiasing: true }
                }
            }
        }
        Rectangle {   // the white part
            id: white
            x: 8 * menu.u
            y: menu.over + 8 * menu.u
            width: 274 * menu.u
            height: parent.height - y - 9 * menu.u
            radius: 4 * menu.u
            color: "#ffffff"
            border { width: 1; color: "#2c4459" }
            Rectangle {   // paler at the search field
                anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 1 }
                height: 50 * menu.u
                radius: 3 * menu.u
                color: "#f0f5fb"
                Rectangle { width: parent.width; height: 6; color: parent.color }
                Rectangle { width: parent.width; height: 1; color: "#d5e1ee" }
            }
            ListView {
                id: list
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 4 * menu.u }
                height: white.height - 50 * menu.u - (search.text ? 0 : 36 * menu.u) - 6 * menu.u
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                currentIndex: -1
                readonly property bool big: !search.text && !box.all
                model: search.text ? apps.search(search.text) : box.all ? menu.tree() : apps.pick(menu.pinned).slice(0, 10)
                delegate: Item {
                    width: list.width
                    height: (list.big ? 41.2 : 24) * menu.u
                    readonly property bool marked: ListView.isCurrentItem || area.containsMouse
                    Rectangle {
                        anchors.fill: parent
                        visible: parent.marked
                        radius: 3 * menu.u
                        border { width: 1; color: "#aecff7" }
                        gradient: Gradient { GradientStop { position: 0; color: "#f3f8fe" } GradientStop { position: 1; color: "#d3e6fc" } }
                    }
                    PlasmaCore.IconItem {
                        id: pic
                        x: (list.big ? 4 : 5 + (modelData.deep ? 16 : 0)) * menu.u
                        anchors.verticalCenter: parent.verticalCenter
                        width: (list.big ? 32 : 18) * menu.u
                        height: width
                        usesPlasmaTheme: false
                        source: modelData.path ? "folder" : modelData.icon
                    }
                    Text {
                        anchors { left: pic.right; leftMargin: (list.big ? 9 : 6) * menu.u; right: parent.right; verticalCenter: parent.verticalCenter }
                        text: modelData.name
                        elide: Text.ElideRight
                        color: "#14191f"
                        font { family: menu.face; pixelSize: 13 * menu.u }
                        renderType: Text.NativeRendering
                    }
                    MouseArea {
                        id: area
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: {
                            if (modelData.path) {
                                var g = Object.assign({}, menu.openGroups), y = list.contentY;
                                g[modelData.path] = !g[modelData.path];
                                menu.openGroups = g;
                                list.contentY = y;
                            } else menu.start(modelData);
                        }
                    }
                }
            }
            Item {   // All Programs / Back
                visible: !search.text
                anchors { left: parent.left; right: parent.right; margins: 5 * menu.u; bottom: parent.bottom; bottomMargin: 52 * menu.u }
                height: 32 * menu.u
                Rectangle { x: 8 * menu.u; y: -1; width: parent.width - 16 * menu.u; height: 1; color: "#d6e5f5" }
                Rectangle {
                    anchors { fill: parent; topMargin: 3 }
                    visible: allArea.containsMouse
                    radius: 3 * menu.u
                    border { width: 1; color: "#aecff7" }
                    color: "#e2eefc"
                }
                Canvas {
                    x: 11 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 10 * menu.u; height: 12 * menu.u
                    rotation: box.all ? 180 : 0
                    onPaint: { var c = getContext("2d"); c.fillStyle = "#111"; c.beginPath(); c.moveTo(width * .2, 0); c.lineTo(width * .8, height / 2); c.lineTo(width * .2, height); c.fill(); }
                }
                Text { x: 40 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: box.all ? "Back" : "All Programs"; color: "#14191f"; font { family: menu.face; pixelSize: 13 * menu.u } renderType: Text.NativeRendering }
                MouseArea { id: allArea; anchors.fill: parent; hoverEnabled: true; onClicked: { box.all = !box.all; list.positionViewAtBeginning(); } }
            }
            Rectangle {   // search
                x: 14 * menu.u
                anchors { bottom: parent.bottom; bottomMargin: 12 * menu.u }
                width: parent.width - 32 * menu.u
                height: 25 * menu.u
                border { width: 1; color: "#7a93ad" }
                TextInput {
                    id: search
                    anchors { left: parent.left; leftMargin: 7 * menu.u; right: glass.left; verticalCenter: parent.verticalCenter }
                    font { family: menu.face; pixelSize: 13 * menu.u }
                    color: "#111"
                    clip: true
                    focus: true
                    selectByMouse: true
                    onTextChanged: list.currentIndex = text ? 0 : -1
                    Keys.onUpPressed: list.decrementCurrentIndex()
                    Keys.onDownPressed: list.incrementCurrentIndex()
                    Keys.onEscapePressed: text ? text = "" : menu.visible = false
                    onAccepted: { var a = list.model[list.currentIndex]; if (a && !a.path) menu.start(a); }
                    Text { visible: !search.text; anchors.verticalCenter: parent.verticalCenter; text: "Search programs and files"; color: "#7d7d7d"; font { family: menu.face; pixelSize: 13 * menu.u; italic: true } renderType: Text.NativeRendering }
                }
                Canvas {
                    id: glass
                    anchors { right: parent.right; rightMargin: 6 * menu.u; verticalCenter: parent.verticalCenter }
                    width: 15 * menu.u; height: width
                    onPaint: { var c = getContext("2d"), k = width / 15; c.scale(k, k); c.strokeStyle = "#2a78c8"; c.lineWidth = 2; c.beginPath(); c.arc(9, 6, 4.4, 0, 7); c.stroke(); c.lineWidth = 2.6; c.beginPath(); c.moveTo(6, 9.3); c.lineTo(1.6, 13.6); c.stroke(); }
                }
            }
        }

        // the links
        Column {
            x: 289 * menu.u
            y: menu.over + 46 * menu.u
            width: 150 * menu.u
            Repeater {
                model: [{name: apps.userName, place: "HOME", icon: "user-home"}, {name: "Documents", place: "DOCUMENTS", icon: "folder-documents"}, {name: "Pictures", place: "PICTURES", icon: "folder-pictures"},
                        {name: "Music", place: "MUSIC", icon: "folder-music"}, {}, {name: "Downloads", place: "DOWNLOAD", icon: "folder-downloads"}, {name: "Computer", place: "file:///", icon: "computer"}, {},
                        {name: "Control Panel", id: "systemsettings", icon: "preferences-system"}, {name: "Network", cmd: "systemsettings kcm_networkmanagement", icon: "preferences-system-network"},
                        {name: "Default Programs", cmd: "systemsettings kcm_componentchooser", icon: "preferences-desktop-default-applications"}, {name: "Help and Support", id: "meridian-about", icon: "help-browser"}]
                Item {
                    width: parent.width
                    height: (modelData.name ? 36.5 : 6) * menu.u
                    Rectangle { visible: !modelData.name; x: 5 * menu.u; y: 2; width: parent.width - 12 * menu.u; height: 1; color: "#5011202d" }
                    Rectangle { visible: !modelData.name; x: 5 * menu.u; y: 3; width: parent.width - 12 * menu.u; height: 1; color: "#40ffffff" }
                    Rectangle {
                        anchors.fill: parent
                        visible: link.containsMouse && !!modelData.name
                        radius: 3 * menu.u
                        border { width: 1; color: "#80d5ecff" }
                        gradient: Gradient { GradientStop { position: 0; color: "#30ffffff" } GradientStop { position: .5; color: "#18ffffff" } GradientStop { position: 1; color: "#50a8d8f8" } }
                    }
                    Text { x: 7 * menu.u; width: parent.width - 2 * x; elide: Text.ElideRight; anchors.verticalCenter: parent.verticalCenter; text: modelData.name || ""; color: "#fff"; font { family: menu.face; pixelSize: 13 * menu.u } renderType: Text.NativeRendering }
                    MouseArea { id: link; anchors.fill: parent; hoverEnabled: true; enabled: !!modelData.name; onContainsMouseChanged: menu.hot = containsMouse ? modelData.icon : ""; onClicked: menu.start(modelData) }
                }
            }
        }
        Item {   // the user's picture under its glass frame; shows the link's icon meanwhile
            x: 328 * menu.u; y: 0; width: 72 * menu.u; height: width
            Item {
                anchors.fill: parent
                opacity: menu.hot ? 0 : 1
                Behavior on opacity { NumberAnimation { duration: 160 } }
                Image {
                    x: parent.width * .176; y: parent.height * .16; width: parent.width * .648; height: width
                    source: apps.user.faceIconUrl.toString() ? apps.user.faceIconUrl : "file:///usr/share/meridian/themes/user.png"
                    onStatusChanged: if (status === Image.Error) source = "file:///usr/share/meridian/themes/user.png"
                    fillMode: Image.PreserveAspectCrop
                    mipmap: true
                }
                Image { anchors.fill: parent; source: "file:///usr/share/meridian/themes/userframe.png"; mipmap: true }
            }
            PlasmaCore.IconItem { anchors { fill: parent; margins: 4 * menu.u } usesPlasmaTheme: false; source: menu.hot || "computer"; opacity: menu.hot ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 160 } } }
        }
        Row {   // Shut down, and the arrow with the rest
            x: 290 * menu.u
            anchors { bottom: parent.bottom; bottomMargin: 21 * menu.u }
            Repeater {
                model: ["Shut down", ""]
                Rectangle {
                    width: (index ? 25 : 78) * menu.u
                    height: 24 * menu.u
                    radius: 2 * menu.u
                    border { width: 1; color: "#152a3b" }
                    gradient: Gradient {
                        GradientStop { position: 0; color: off.containsMouse ? "#9fc9e4" : "#88a7bf" }
                        GradientStop { position: .49; color: off.containsMouse ? "#6fa9cd" : "#5f839e" }
                        GradientStop { position: .5; color: off.containsMouse ? "#3a7fae" : "#3b6180" }
                        GradientStop { position: 1; color: off.containsMouse ? "#66b5dd" : "#5688a8" }
                    }
                    Rectangle { anchors { fill: parent; margins: 1 } color: "transparent"; radius: 1; border { width: 1; color: "#60ffffff" } }
                    Text { anchors.centerIn: parent; text: index ? "" : "Shut down"; color: "#fff"; font { family: menu.face; pixelSize: 13 * menu.u } renderType: Text.NativeRendering }
                    Canvas { visible: !!index; anchors.centerIn: parent; width: 5 * menu.u; height: 8 * menu.u; onPaint: { var c = getContext("2d"); c.fillStyle = "#fff"; c.moveTo(0, 0); c.lineTo(width, height / 2); c.lineTo(0, height); c.fill(); } }
                    MouseArea { id: off; anchors.fill: parent; hoverEnabled: true; onClicked: index ? box.more = !box.more : menu.start({act: "off"}) }
                }
            }
        }
        Rectangle {
            visible: box.more
            x: parent.width - width - 6 * menu.u
            anchors { bottom: parent.bottom; bottomMargin: 48 * menu.u }
            width: 130 * menu.u
            height: acts.height + 6
            color: "#f1f1f1"
            border { width: 1; color: "#979797" }
            Column {
                id: acts
                x: 3; y: 3; width: parent.width - 6
                Repeater {
                    model: [{name: "Log off", act: "out"}, {name: "Lock", act: "lock"}, {name: "Restart", act: "restart"}, {name: "Sleep", act: "sleep"}]
                    Rectangle {
                        width: acts.width; height: 24 * menu.u; radius: 2
                        color: one.containsMouse ? "#dcebfb" : "transparent"
                        border { width: one.containsMouse ? 1 : 0; color: "#aecff7" }
                        Text { x: 26 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.name; color: "#111"; font { family: menu.face; pixelSize: 13 * menu.u } renderType: Text.NativeRendering }
                        MouseArea { id: one; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                    }
                }
            }
        }
    }
}
