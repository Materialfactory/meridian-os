// A floating sheet: search, pinned programs, places, and the user with the power button
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore

Popup {
    id: menu
    readonly property real u: root.u * Math.min(1, (screen.height - root.height - 24 * root.u) / (726 * root.u))   // smaller on low screens
    readonly property string face: "Meridian UI"
    left: screen.x + (screen.width - box.width) / 2
    top: screen.y + screen.height - root.height - box.height - 12 * u
    onOpened: { box.all = false; box.power = false; search.text = ""; search.forceActiveFocus(); }
    function start(a) { visible = false; apps.go(a); }
    readonly property var pinned: ["org.kde.falkon", "org.kde.dolphin", "org.kde.discover", "systemsettings", "org.kde.kwrite", "org.kde.kcalc", "org.kde.kolourpaint", "org.kde.gwenview", "org.kde.spectacle",
                                   "org.kde.konsole", "org.kde.okular", "org.kde.plasma-systemmonitor", "meridian-mixer", "org.kde.ark", "meridian-install", "meridian-about"]

    component Label: Text { color: "#1b1b1b"; font { family: menu.face; pixelSize: 13 * menu.u } renderType: Text.NativeRendering; elide: Text.ElideRight }
    component Chip: Rectangle {
        property alias text: words.text
        signal used()
        width: words.width + 22 * menu.u; height: 28 * menu.u; radius: 4 * menu.u
        color: chip.containsMouse ? "#f5f7fa" : "#ffffff"
        border { width: 1; color: "#d9dde3" }
        Label { id: words; anchors.centerIn: parent; font.pixelSize: 12 * menu.u }
        MouseArea { id: chip; anchors.fill: parent; hoverEnabled: true; onClicked: parent.used() }
    }

    mainItem: Item {
        id: box
        property bool all: false
        property bool power: false
        readonly property string find: search.text
        width: 642 * menu.u
        height: 726 * menu.u
        focus: true
        Rectangle { anchors.fill: parent; radius: 8 * menu.u; color: "#fbf1f4fa"; border { width: 1; color: "#b4bcc8" } }
        MouseArea { anchors.fill: parent; onClicked: box.power = false }

        Rectangle {   // search
            x: 32 * menu.u; y: 28 * menu.u; width: parent.width - 2 * x; height: 38 * menu.u; radius: height / 2
            color: "#ffffff"
            border { width: 1; color: search.activeFocus && search.text ? "#0067c0" : "#d5dae1" }
            Canvas {
                id: lens
                x: 15 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 15 * menu.u; height: width
                onPaint: { var c = getContext("2d"), k = width / 15; c.scale(k, k); c.strokeStyle = "#444"; c.lineWidth = 1.4; c.beginPath(); c.arc(6, 6, 4.6, 0, 7); c.stroke(); c.beginPath(); c.moveTo(9.4, 9.4); c.lineTo(14, 14); c.stroke(); }
            }
            TextInput {
                id: search
                anchors { left: lens.right; leftMargin: 11 * menu.u; right: parent.right; rightMargin: 16 * menu.u; verticalCenter: parent.verticalCenter }
                font { family: menu.face; pixelSize: 14 * menu.u }
                color: "#1b1b1b"; clip: true; focus: true; selectByMouse: true
                onTextChanged: hits.currentIndex = 0
                Keys.onUpPressed: hits.decrementCurrentIndex()
                Keys.onDownPressed: hits.incrementCurrentIndex()
                Keys.onEscapePressed: text ? text = "" : menu.visible = false
                onAccepted: { var a = text ? hits.model[hits.currentIndex] : null; if (a) menu.start(a); }
                Label { visible: !search.text; anchors.verticalCenter: parent.verticalCenter; text: "Search for apps, settings, and documents"; color: "#6b7078"; font.pixelSize: 14 * menu.u }
            }
        }

        Item {   // first page
            visible: !box.all && !box.find
            anchors.fill: parent
            Label { x: 64 * menu.u; y: 92 * menu.u; text: "Pinned"; font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
            Chip { anchors { right: parent.right; rightMargin: 62 * menu.u } y: 87 * menu.u; text: "All apps  \u203a"; onUsed: { box.all = true; every.positionViewAtBeginning(); } }
            Grid {
                x: 33 * menu.u; y: 130 * menu.u; columns: 6
                Repeater {
                    model: apps.pick(menu.pinned).slice(0, 18)
                    Item {
                        width: 96 * menu.u; height: 84 * menu.u
                        Rectangle { anchors.fill: parent; radius: 4 * menu.u; color: "#ffffff"; opacity: a1.pressed ? .5 : a1.containsMouse ? .85 : 0 }
                        PlasmaCore.IconItem { x: 32 * menu.u; y: 14 * menu.u; width: 32 * menu.u; height: width; usesPlasmaTheme: false; source: modelData.icon; scale: a1.pressed ? .86 : 1; Behavior on scale { NumberAnimation { duration: 90 } } }
                        Label { x: 4 * menu.u; y: 55 * menu.u; width: parent.width - 2 * x; horizontalAlignment: Text.AlignHCenter; text: modelData.name; font.pixelSize: 12 * menu.u }
                        MouseArea { id: a1; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                    }
                }
            }
            Label { x: 64 * menu.u; y: 420 * menu.u; text: "Recommended"; font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
            Grid {
                x: 48 * menu.u; y: 454 * menu.u; columns: 2
                Repeater {
                    model: [{name: "Documents", more: "Your files", icon: "folder-documents", place: "DOCUMENTS"}, {name: "Downloads", more: "From the internet", icon: "folder-downloads", place: "DOWNLOAD"},
                            {name: "Pictures", more: "Photos and screenshots", icon: "folder-pictures", place: "PICTURES"}, {name: "Music", more: "Songs and albums", icon: "folder-music", place: "MUSIC"},
                            {name: "Videos", more: "Films and recordings", icon: "folder-videos", place: "VIDEOS"}, {name: "This PC", more: "Disks and devices", icon: "computer", place: "file:///"}]
                    Item {
                        width: 272 * menu.u; height: 56 * menu.u
                        Rectangle { anchors.fill: parent; radius: 4 * menu.u; color: "#ffffff"; opacity: a2.containsMouse ? .85 : 0 }
                        PlasmaCore.IconItem { x: 14 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 32 * menu.u; height: width; usesPlasmaTheme: false; source: modelData.icon }
                        Label { x: 60 * menu.u; y: 10 * menu.u; text: modelData.name; font.pixelSize: 13 * menu.u }
                        Label { x: 60 * menu.u; y: 29 * menu.u; text: modelData.more; color: "#666b73"; font.pixelSize: 12 * menu.u }
                        MouseArea { id: a2; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                    }
                }
            }
        }

        Item {   // all of them, by letter
            visible: box.all && !box.find
            anchors.fill: parent
            Label { x: 64 * menu.u; y: 92 * menu.u; text: "All apps"; font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
            Chip { anchors { right: parent.right; rightMargin: 62 * menu.u } y: 87 * menu.u; text: "\u2039  Back"; onUsed: box.all = false }
            ListView {
                id: every
                x: 48 * menu.u; y: 128 * menu.u; width: parent.width - 2 * x; height: 520 * menu.u
                clip: true; boundsBehavior: Flickable.StopAtBounds
                model: {
                    var out = [], last = "";
                    apps.all().forEach(function (a) { var c = a.name[0].toUpperCase(); if (c !== last) out.push({letter: c}); last = c; out.push(a); });
                    return out;
                }
                delegate: Item {
                    width: every.width; height: 40 * menu.u
                    Rectangle { anchors { fill: parent; bottomMargin: 2 } radius: 4 * menu.u; color: "#ffffff"; opacity: a3.containsMouse && !modelData.letter ? .85 : 0 }
                    Label { visible: !!modelData.letter; x: 20 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.letter || ""; font.weight: Font.DemiBold }
                    PlasmaCore.IconItem { visible: !modelData.letter; x: 14 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 24 * menu.u; height: width; usesPlasmaTheme: false; source: modelData.icon || "" }
                    Label { visible: !modelData.letter; x: 52 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.name || "" }
                    MouseArea { id: a3; anchors.fill: parent; hoverEnabled: true; enabled: !modelData.letter; onClicked: menu.start(modelData) }
                }
            }
        }

        Item {   // found
            visible: !!box.find
            anchors.fill: parent
            Label { x: 40 * menu.u; y: 90 * menu.u; text: hits.count ? "Best match" : "Nothing found for \u201c" + box.find + "\u201d"; font { pixelSize: 13 * menu.u; weight: Font.DemiBold } }
            ListView {
                id: hits
                x: 32 * menu.u; y: 118 * menu.u; width: 300 * menu.u; height: 520 * menu.u
                clip: true; boundsBehavior: Flickable.StopAtBounds
                model: box.find ? apps.search(box.find) : []
                delegate: Item {
                    width: hits.width; height: (index ? 42 : 68) * menu.u
                    Rectangle { anchors { fill: parent; bottomMargin: 2 } radius: 4 * menu.u; color: "#ffffff"; opacity: ListView.isCurrentItem || a4.containsMouse ? .9 : 0 }
                    Rectangle { visible: parent.ListView.isCurrentItem; width: 3 * menu.u; height: 18 * menu.u; radius: 2; color: "#0067c0"; anchors.verticalCenter: parent.verticalCenter }
                    PlasmaCore.IconItem { x: 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: (index ? 24 : 40) * menu.u; height: width; usesPlasmaTheme: false; source: modelData.icon }
                    Column { x: (index ? 48 : 64) * menu.u; anchors.verticalCenter: parent.verticalCenter; Label { text: modelData.name } Label { visible: !index; text: "App"; color: "#666b73"; font.pixelSize: 12 * menu.u } }
                    MouseArea { id: a4; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                }
            }
            Rectangle {   // the chosen one, large
                readonly property var one: hits.model.length ? hits.model[Math.max(0, hits.currentIndex)] : null
                visible: !!one
                x: 344 * menu.u; y: 118 * menu.u; width: 266 * menu.u; height: 300 * menu.u; radius: 8 * menu.u; color: "#ffffff"; border { width: 1; color: "#dfe3e9" }
                PlasmaCore.IconItem { anchors.horizontalCenter: parent.horizontalCenter; y: 34 * menu.u; width: 64 * menu.u; height: width; usesPlasmaTheme: false; source: parent.one ? parent.one.icon : "" }
                Label { width: parent.width; y: 112 * menu.u; horizontalAlignment: Text.AlignHCenter; text: parent.one ? parent.one.name : ""; font { pixelSize: 19 * menu.u; weight: Font.DemiBold } }
                Label { width: parent.width; y: 140 * menu.u; horizontalAlignment: Text.AlignHCenter; text: "App"; color: "#666b73" }
                Rectangle { x: 16 * menu.u; y: 180 * menu.u; width: parent.width - 2 * x; height: 1; color: "#e6e9ee" }
                Rectangle {
                    x: 12 * menu.u; y: 194 * menu.u; width: parent.width - 2 * x; height: 36 * menu.u; radius: 4 * menu.u; color: a5.containsMouse ? "#eef2f8" : "transparent"
                    Label { x: 14 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: "Open"; color: "#0067c0" }
                    MouseArea { id: a5; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(parent.parent.one) }
                }
            }
        }

        Item {   // the user, and power
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 1 }
            height: 64 * menu.u
            Rectangle { anchors.fill: parent; radius: 8 * menu.u; color: "#e4e9f2" }
            Rectangle { width: parent.width; height: 10 * menu.u; color: "#e4e9f2" }
            Rectangle { width: parent.width; height: 1; color: "#d3d9e3" }
            Rectangle {
                x: 52 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: name.width + 62 * menu.u; height: 44 * menu.u; radius: 4 * menu.u; color: "#ffffff"; opacity: a6.containsMouse ? .7 : 0
            }
            Canvas {   // a round picture
                id: face
                x: 62 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 32 * menu.u; height: width
                readonly property string from: apps.user.faceIconUrl.toString() || "file:///usr/share/meridian/themes/user.png"
                Component.onCompleted: loadImage(from)
                onImageLoaded: requestPaint()
                onPaint: { var c = getContext("2d"); c.reset(); c.beginPath(); c.arc(width / 2, height / 2, width / 2, 0, 7); c.clip(); if (isImageLoaded(from)) c.drawImage(from, 0, 0, width, height); else { c.fillStyle = "#9fb2c8"; c.fill(); } }
            }
            Label { id: name; x: 106 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: apps.userName }
            MouseArea { id: a6; x: 52 * menu.u; width: name.width + 62 * menu.u; height: parent.height; hoverEnabled: true; onClicked: menu.start({cmd: "systemsettings kcm_users"}) }
            Rectangle {
                anchors { right: parent.right; rightMargin: 52 * menu.u; verticalCenter: parent.verticalCenter }
                width: 40 * menu.u; height: width; radius: 4 * menu.u; color: a7.containsMouse || box.power ? "#b8ffffff" : "transparent"
                Canvas { anchors.centerIn: parent; width: 18 * menu.u; height: width; onPaint: { var c = getContext("2d"), k = width / 18; c.scale(k, k); c.strokeStyle = "#1b1b1b"; c.lineWidth = 1.5; c.lineCap = "round"; c.beginPath(); c.arc(9, 10, 6.6, -Math.PI / 2 + .62, 1.5 * Math.PI - .62); c.stroke(); c.beginPath(); c.moveTo(9, 1.6); c.lineTo(9, 8.4); c.stroke(); } }
                MouseArea { id: a7; anchors.fill: parent; hoverEnabled: true; onClicked: box.power = !box.power }
            }
        }
        Rectangle {
            visible: box.power
            anchors { right: parent.right; rightMargin: 24 * menu.u; bottom: parent.bottom; bottomMargin: 62 * menu.u }
            width: 150 * menu.u; height: acts.height + 8 * menu.u; radius: 8 * menu.u; color: "#fbfcfe"; border { width: 1; color: "#c3cad4" }
            Column {
                id: acts
                x: 4 * menu.u; y: x; width: parent.width - 2 * x
                Repeater {
                    model: [{name: "Lock", act: "lock", icon: "system-lock-screen"}, {name: "Sign out", act: "out", icon: "system-log-out"}, {name: "Sleep", act: "sleep", icon: "system-suspend"}, {name: "Shut down", act: "off", icon: "system-shutdown"}, {name: "Restart", act: "restart", icon: "system-reboot"}]
                    Rectangle {
                        width: acts.width; height: 34 * menu.u; radius: 4 * menu.u; color: a8.containsMouse ? "#e9edf4" : "transparent"
                        PlasmaCore.IconItem { x: 10 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 16 * menu.u; height: width; source: modelData.icon }
                        Label { x: 38 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.name }
                        MouseArea { id: a8; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                    }
                }
            }
        }
    }
}
