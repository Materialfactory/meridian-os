// The start menu of the Default theme: a greeting, a search field, tiles, places and every program
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore

Popup {
    id: menu
    readonly property real u: root.u * Math.min(1, (screen.height - root.height - 40 * root.u) / (640 * root.u))   // smaller on low screens
    readonly property bool dark: root.dark
    readonly property color ink: dark ? "#eef1f5" : "#1b202a"
    readonly property color dim: dark ? "#a5aebb" : "#5a6372"
    readonly property color accent: dark ? "#6ea8ff" : "#2650d0"
    readonly property color over: dark ? "#ffffff" : "#1b2b52"
    left: screen.x + (screen.width - box.width) / 2
    top: screen.y + screen.height - root.height - box.height - 26 * u
    onOpened: { box.all = false; search.text = ""; hour.start(); search.forceActiveFocus(); }
    function start(a) { visible = false; apps.go(a); }
    readonly property var pinned: ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "org.kde.kwrite", "org.kde.discover", "systemsettings", "org.kde.gwenview", "org.kde.kolourpaint",
                                   "org.kde.kcalc", "org.kde.okular", "org.kde.spectacle", "org.kde.plasma-systemmonitor", "meridian-mixer", "meridian-install", "meridian-about"]

    component Label: Text { color: menu.ink; font { family: "Inter"; pixelSize: 13 * menu.u } renderType: Text.NativeRendering; elide: Text.ElideRight }
    component Glow: Rectangle { property bool hot; property bool down; anchors.fill: parent; radius: 14 * menu.u; color: menu.over; opacity: down ? .18 : hot ? .11 : .055 }
    component Dot: Item {   // a round button with a picture
        property alias icon: picture.source
        property string tip
        signal used()
        width: 40 * menu.u; height: width
        Rectangle { anchors.fill: parent; radius: width / 2; color: menu.over; opacity: dot.pressed ? .22 : dot.containsMouse ? .15 : .07 }
        PlasmaCore.IconItem { id: picture; anchors.centerIn: parent; roundToIconSize: false; width: 20 * menu.u; height: width }
        Label { visible: dot.containsMouse; anchors { top: parent.bottom; topMargin: 3 * menu.u; horizontalCenter: parent.horizontalCenter } text: parent.tip; color: menu.dim; font.pixelSize: 11 * menu.u }
        MouseArea { id: dot; anchors.fill: parent; hoverEnabled: true; onClicked: parent.used(); Accessible.role: Accessible.Button; Accessible.name: parent.tip }
    }

    mainItem: Item {
        id: box
        property bool all: false
        property string hello
        property string day
        readonly property string find: search.text
        width: 720 * menu.u
        height: 624 * menu.u
        focus: true
        Timer {
            id: hour
            interval: 1; onTriggered: {
                var n = new Date(), h = n.getHours();
                box.hello = (h < 5 ? "Good night" : h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening") + (apps.userName ? ", " + apps.userName : "");
                box.day = Qt.formatDate(n, "dddd, d MMMM");
            }
        }
        Rectangle { anchors.fill: parent; radius: 24 * menu.u; color: menu.dark ? "#f5141a26" : "#f8f7f9fd"; border { width: 1; color: menu.dark ? "#38ffffff" : "#331b2b52" } }

        // who and when, and the ways out
        Label { x: 34 * menu.u; y: 28 * menu.u; width: 440 * menu.u; text: box.hello; font { pixelSize: 25 * menu.u; weight: Font.DemiBold } }
        Label { x: 35 * menu.u; y: 62 * menu.u; text: box.day; color: menu.dim; font.pixelSize: 14 * menu.u }
        Row {
            anchors { right: parent.right; rightMargin: 30 * menu.u }
            y: 32 * menu.u; spacing: 10 * menu.u
            Dot { icon: "system-lock-screen"; tip: "Lock"; onUsed: menu.start({act: "lock"}) }
            Dot { icon: "system-log-out"; tip: "Sign out"; onUsed: menu.start({act: "out"}) }
            Dot { icon: "system-reboot"; tip: "Restart"; onUsed: menu.start({act: "restart"}) }
            Dot { icon: "system-shutdown"; tip: "Shut down"; onUsed: menu.start({act: "off"}) }
        }

        Rectangle {   // search
            x: 30 * menu.u; y: 104 * menu.u; width: parent.width - 2 * x; height: 48 * menu.u; radius: 16 * menu.u
            color: menu.dark ? "#14ffffff" : "#ffffff"
            border { width: search.text ? 2 : 1; color: search.text ? menu.accent : menu.dark ? "#30ffffff" : "#2c1b2b52" }
            PlasmaCore.IconItem { id: lens; x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter; roundToIconSize: false; width: 20 * menu.u; height: width; source: "search" }
            TextInput {
                id: search
                anchors { left: lens.right; leftMargin: 12 * menu.u; right: parent.right; rightMargin: 16 * menu.u; verticalCenter: parent.verticalCenter }
                font { family: "Inter"; pixelSize: 15 * menu.u }
                color: menu.ink; clip: true; focus: true; selectByMouse: true; selectionColor: menu.accent
                onTextChanged: hits.currentIndex = 0
                Keys.onUpPressed: hits.decrementCurrentIndex()
                Keys.onDownPressed: hits.incrementCurrentIndex()
                Keys.onEscapePressed: text ? text = "" : menu.visible = false
                onAccepted: { var a = text ? hits.model[hits.currentIndex] : null; if (a) menu.start(a); }
                Label { visible: !search.text; anchors.verticalCenter: parent.verticalCenter; text: "Search programs and settings"; color: menu.dim; font.pixelSize: 15 * menu.u }
            }
        }

        Label { x: 34 * menu.u; y: 172 * menu.u; text: box.find ? (hits.count ? "Found" : "Nothing found for \u201c" + box.find + "\u201d") : box.all ? "All programs" : "Programs"; font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
        Item {
            visible: !box.find
            anchors { right: parent.right; rightMargin: 30 * menu.u }
            y: 166 * menu.u; width: more.width + 26 * menu.u; height: 30 * menu.u
            Glow { radius: height / 2; hot: a0.containsMouse; down: a0.pressed }
            Label { id: more; anchors.centerIn: parent; text: box.all ? "\u2039  Back" : "Show all  \u203a"; color: menu.accent; font { pixelSize: 12 * menu.u; weight: Font.Medium } }
            MouseArea { id: a0; anchors.fill: parent; hoverEnabled: true; onClicked: { box.all = !box.all; every.positionViewAtBeginning(); } }
        }

        Item {   // first page
            visible: !box.all && !box.find
            anchors.fill: parent
            Grid {
                x: 30 * menu.u; y: 206 * menu.u; columns: 5; spacing: 10 * menu.u
                Repeater {
                    model: apps.pick(menu.pinned).slice(0, 15)
                    Item {
                        width: 124 * menu.u; height: 86 * menu.u
                        Glow { hot: a1.containsMouse; down: a1.pressed }
                        PlasmaCore.IconItem { anchors.horizontalCenter: parent.horizontalCenter; y: 11 * menu.u; width: 40 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.icon; scale: a1.pressed ? .9 : 1 }
                        Label { x: 6 * menu.u; y: 59 * menu.u; width: parent.width - 2 * x; horizontalAlignment: Text.AlignHCenter; text: modelData.name; font.pixelSize: 12 * menu.u }
                        MouseArea { id: a1; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                    }
                }
            }
            Label { x: 34 * menu.u; y: 504 * menu.u; text: "Your files"; font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
            Row {
                x: 30 * menu.u; y: 534 * menu.u; spacing: 10 * menu.u
                Repeater {
                    model: [{name: "Home", icon: "user-home", place: "HOME"}, {name: "Documents", icon: "folder-documents", place: "DOCUMENTS"}, {name: "Downloads", icon: "folder-downloads", place: "DOWNLOAD"},
                            {name: "Pictures", icon: "folder-pictures", place: "PICTURES"}, {name: "Music", icon: "folder-music", place: "MUSIC"}]
                    Item {
                        width: 124 * menu.u; height: 56 * menu.u
                        Glow { hot: a2.containsMouse; down: a2.pressed }
                        PlasmaCore.IconItem { x: 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 28 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.icon }
                        Label { x: 46 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: parent.width - x - 4 * menu.u; text: modelData.name; font.pixelSize: 12 * menu.u }
                        MouseArea { id: a2; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                    }
                }
            }
        }

        GridView {   // all of them
            id: every
            visible: box.all && !box.find
            x: 30 * menu.u; y: 206 * menu.u; width: parent.width - 2 * x + 10 * menu.u; height: 392 * menu.u
            clip: true; boundsBehavior: Flickable.StopAtBounds
            cellWidth: 223 * menu.u; cellHeight: 54 * menu.u
            model: box.all ? apps.all() : []
            delegate: Item {
                width: every.cellWidth; height: every.cellHeight
                Item {
                    width: 213 * menu.u; height: 46 * menu.u
                    Glow { hot: a3.containsMouse; down: a3.pressed; radius: 12 * menu.u }
                    PlasmaCore.IconItem { x: 10 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 28 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.icon }
                    Label { x: 48 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: parent.width - x - 8 * menu.u; text: modelData.name }
                    MouseArea { id: a3; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                }
            }
        }

        ListView {   // found
            id: hits
            visible: !!box.find
            x: 30 * menu.u; y: 206 * menu.u; width: parent.width - 2 * x; height: 392 * menu.u
            clip: true; boundsBehavior: Flickable.StopAtBounds; spacing: 6 * menu.u
            model: box.find ? apps.search(box.find) : []
            delegate: Item {
                width: hits.width; height: 56 * menu.u
                Glow { hot: a4.containsMouse || parent.ListView.isCurrentItem; down: a4.pressed }
                Rectangle { visible: parent.ListView.isCurrentItem; x: 0; anchors.verticalCenter: parent.verticalCenter; width: 4 * menu.u; height: 24 * menu.u; radius: 2 * menu.u; color: menu.accent }
                PlasmaCore.IconItem { x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 32 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.icon }
                Label { x: 62 * menu.u; y: (modelData.more ? 10 : 20) * menu.u; text: modelData.name; font { pixelSize: 14 * menu.u; weight: Font.Medium } }
                Label { x: 62 * menu.u; y: 31 * menu.u; width: parent.width - x - 14 * menu.u; text: modelData.more; color: menu.dim; font.pixelSize: 12 * menu.u }
                MouseArea { id: a4; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
            }
        }
    }
}
