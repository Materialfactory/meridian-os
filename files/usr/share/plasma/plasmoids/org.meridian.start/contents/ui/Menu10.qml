// Dark sheet: a narrow strip, the list of programs by letter, and tiles; typing turns it into the search
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore

Popup {
    id: menu
    readonly property real u: root.u * Math.min(1, (screen.height - root.height) / (650 * root.u))
    readonly property bool finder: root.look === "search10"      // opened from the search field
    readonly property bool finding: finder || search.text !== ""
    readonly property color accent: "#0078d7"
    left: screen.x + (finder ? Math.round(48 * root.u) : 0)
    top: screen.y + screen.height - root.height - box.height
    onOpened: { box.power = false; box.wide = false; search.text = ""; every.positionViewAtBeginning(); search.forceActiveFocus(); clock.set(); }
    function start(a) { visible = false; apps.go(a); }

    component Label: Text { color: "#ffffff"; font { family: "Meridian UI"; pixelSize: 13 * menu.u } renderType: Text.NativeRendering; elide: Text.ElideRight }
    component Pic: PlasmaCore.IconItem { usesPlasmaTheme: false; height: width }
    function onTile(icon) { return icon === "meridian-logo" ? "/usr/share/icons/MeridianDark/apps/scalable/meridian-logo.svg" : icon; }   // the white logo, as the tiles are blue
    component Lens: Canvas { property color ink: "#444"; width: 15 * menu.u; height: width; onPaint: { var c = getContext("2d"), k = width / 16; c.scale(k, k); c.strokeStyle = ink; c.lineWidth = 1.4; c.beginPath(); c.arc(10, 6, 4.8, 0, 7); c.stroke(); c.beginPath(); c.moveTo(6.5, 9.5); c.lineTo(1, 15); c.stroke(); } }
    component Tile: Rectangle {   // sizes in units of one small tile
        id: tile
        property var a: null
        property real w: 2
        property bool plain: true
        default property alias more: inside.data
        width: (w * 52 - 4) * menu.u; height: (w === 1 ? 48 : 100) * menu.u
        color: menu.accent
        scale: ta.pressed ? .96 : 1
        Behavior on scale { NumberAnimation { duration: 80 } }
        Item { id: inside; anchors.fill: parent; clip: true }
        Pic { visible: tile.plain; anchors.centerIn: parent; anchors.verticalCenterOffset: tile.w > 1 ? -5 * menu.u : 0; width: (tile.w > 1 ? 44 : 28) * menu.u; source: tile.a ? menu.onTile(tile.a.icon) : "" }
        Label { visible: tile.w > 1; x: 8 * menu.u; y: parent.height - 23 * menu.u; width: parent.width - 2 * x; text: tile.a ? tile.a.name : ""; font.pixelSize: 12 * menu.u }
        Rectangle { anchors.fill: parent; color: "transparent"; visible: ta.containsMouse; border { width: 2; color: "#9fffffff" } }
        MouseArea { id: ta; anchors.fill: parent; hoverEnabled: true; onClicked: if (tile.a) menu.start(tile.a) }
    }
    function app(id) { var l = apps.pick([id]); return l.length ? l[0] : null; }

    mainItem: Item {
        id: box
        property bool power: false
        property bool wide: false
        width: (menu.finding ? 640 : 632) * menu.u
        height: (menu.finding ? 600 : 612) * menu.u
        focus: true

        Item {   // the menu
            anchors.fill: parent
            visible: !menu.finding
            Rectangle { anchors.fill: parent; color: "#f21f2226" }
            Rectangle { anchors.fill: parent; color: "transparent"; border { width: 1; color: "#40ffffff" } }
            MouseArea { anchors.fill: parent; onClicked: { box.power = false; box.wide = false; } }

            ListView {   // programs
                id: every
                x: 50 * menu.u; y: 8 * menu.u; width: 252 * menu.u; height: parent.height - 12 * menu.u
                clip: true; boundsBehavior: Flickable.StopAtBounds
                model: {
                    var out = [], last = "";
                    apps.all().forEach(function (a) { var c = a.name[0].toUpperCase(); if (c !== last) out.push({letter: c}); last = c; out.push(a); });
                    return out;
                }
                delegate: Item {
                    width: every.width; height: 37 * menu.u
                    Rectangle { anchors.fill: parent; color: "#ffffff"; opacity: la.pressed ? .22 : la.containsMouse && !modelData.letter ? .12 : 0 }
                    Label { visible: !!modelData.letter; x: 8 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.letter || ""; font.pixelSize: 14 * menu.u }
                    Rectangle { visible: !modelData.letter; x: 4 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 32 * menu.u; height: width; color: menu.accent }
                    Pic { visible: !modelData.letter; x: 8 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 24 * menu.u; source: menu.onTile(modelData.icon || "") }
                    Label { visible: !modelData.letter; x: 46 * menu.u; width: parent.width - x; anchors.verticalCenter: parent.verticalCenter; text: modelData.name || "" }
                    MouseArea { id: la; anchors.fill: parent; hoverEnabled: true; enabled: !modelData.letter; onClicked: menu.start(modelData) }
                }
            }

            Item {   // tiles
                x: 312 * menu.u; y: 8 * menu.u
                Label { y: 6 * menu.u; text: "Productivity" }
                Column {
                    y: 34 * menu.u; spacing: 4 * menu.u
                    Row { spacing: 4 * menu.u; Tile { a: menu.app("org.kde.kwrite") } Tile { a: menu.app("org.kde.kcalc") }
                        Tile {   // today
                            id: clock
                            property date now: new Date()
                            function set() { now = new Date(); }
                            a: ({name: "Calendar", cmd: "systemsettings kcm_clock"})
                            plain: false
                            Label { x: 8 * menu.u; y: 8 * menu.u; text: clock.now.toLocaleDateString(Qt.locale(), "dddd") }
                            Label { x: 8 * menu.u; y: 24 * menu.u; text: clock.now.getDate(); font.pixelSize: 38 * menu.u }
                        }
                    }
                    Row { spacing: 4 * menu.u
                        Tile {   // pictures: moves through the wallpapers
                            id: photos
                            property int n: 0
                            w: 4; plain: false
                            a: menu.app("org.kde.gwenview")
                            color: "#10243c"
                            Repeater {
                                model: ["Meridian10/contents/images/2560x1600.jpg", "Meridian11/contents/images/2560x1600.jpg", "Meridian7/contents/images/2560x1600.png"]
                                Image { anchors.fill: parent; source: "file:///usr/share/wallpapers/" + modelData; sourceSize.width: 420; asynchronous: true; fillMode: Image.PreserveAspectCrop; opacity: photos.n % 3 === index ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 700 } } }
                            }
                            Timer { running: menu.visible; interval: 4000; repeat: true; onTriggered: photos.n++ }
                        }
                        Tile { a: menu.app("org.kde.falkon") }
                    }
                }
                Label { y: 252 * menu.u; text: "Explore" }
                Column {
                    y: 280 * menu.u; spacing: 4 * menu.u
                    Row { spacing: 4 * menu.u; Tile { a: menu.app("org.kde.discover") }
                        Grid { columns: 2; spacing: 4 * menu.u; Repeater { model: apps.pick(["org.kde.konsole", "org.kde.spectacle", "org.kde.okular", "org.kde.plasma-systemmonitor"]); Tile { w: 1; a: modelData } } }
                        Tile { a: menu.app("org.kde.kolourpaint") }
                    }
                    Row { spacing: 4 * menu.u; Tile { a: menu.app("org.kde.dolphin") } Tile { w: 4; a: menu.app("meridian-mixer") } }
                }
                Row {
                    y: 496 * menu.u; spacing: 4 * menu.u
                    Tile { a: menu.app("systemsettings") } Tile { a: ({name: "Music", icon: "folder-music", place: "MUSIC"}) } Tile { a: ({name: "Videos", icon: "folder-videos", place: "VIDEOS"}) }
                }
            }

            Rectangle {   // the strip on the left; it opens to show the names
                width: (box.wide ? 256 : 48) * menu.u; height: parent.height
                color: box.wide ? "#1b1e22" : "transparent"
                Behavior on width { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
                clip: true
                component Entry: Item {
                    property string name
                    property var a: null
                    signal used()
                    width: parent.width; height: 48 * menu.u
                    Rectangle { anchors.fill: parent; color: "#ffffff"; opacity: ea.pressed ? .22 : ea.containsMouse ? .12 : 0 }
                    Label { x: 58 * menu.u; anchors.verticalCenter: parent.verticalCenter; visible: box.wide; text: parent.name; width: parent.width - x }
                    MouseArea { id: ea; anchors.fill: parent; hoverEnabled: true; onClicked: { if (parent.a) menu.start(parent.a); parent.used(); } }
                }
                Entry {
                    name: "START"; onUsed: box.wide = !box.wide
                    Column { x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter; spacing: 4 * menu.u; Repeater { model: 3; Rectangle { width: 16 * menu.u; height: 1; color: "#fff" } } }
                }
                Column {
                    anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                    Entry {
                        name: apps.userName; a: ({cmd: "systemsettings kcm_users"})
                        Canvas {
                            x: 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 24 * menu.u; height: width
                            readonly property string from: apps.user.faceIconUrl.toString() || "file:///usr/share/meridian/themes/user.png"
                            Component.onCompleted: loadImage(from)
                            onImageLoaded: requestPaint()
                            onPaint: { var c = getContext("2d"); c.reset(); c.beginPath(); c.arc(width / 2, height / 2, width / 2, 0, 7); c.clip(); if (isImageLoaded(from)) c.drawImage(from, 0, 0, width, height); else { c.fillStyle = "#9fb2c8"; c.fill(); } }
                        }
                    }
                    Entry { name: "Documents"; a: ({place: "DOCUMENTS"})
                        Canvas { x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 16 * menu.u; height: width; onPaint: { var c = getContext("2d"), k = width / 16; c.scale(k, k); c.strokeStyle = "#fff"; c.lineWidth = 1.1; c.beginPath(); c.moveTo(2.5, .6); c.lineTo(10, .6); c.lineTo(13.5, 4); c.lineTo(13.5, 15.4); c.lineTo(2.5, 15.4); c.closePath(); c.moveTo(9.6, .6); c.lineTo(9.6, 4.4); c.lineTo(13.5, 4.4); c.stroke(); } } }
                    Entry { name: "Pictures"; a: ({place: "PICTURES"})
                        Canvas { x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 16 * menu.u; height: width; onPaint: { var c = getContext("2d"), k = width / 16; c.scale(k, k); c.strokeStyle = "#fff"; c.lineWidth = 1.1; c.strokeRect(.6, 2.6, 14.8, 11); c.beginPath(); c.moveTo(1, 11.5); c.lineTo(5, 7); c.lineTo(9, 11); c.lineTo(11, 9); c.lineTo(15, 12.5); c.stroke(); c.beginPath(); c.arc(11.5, 5.6, 1, 0, 7); c.stroke(); } } }
                    Entry { name: "Settings"; a: ({cmd: "systemsettings"})
                        Canvas { x: 15 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 18 * menu.u; height: width; onPaint: { var c = getContext("2d"), k = width / 18; c.scale(k, k); c.translate(9, 9); c.strokeStyle = "#fff"; c.lineWidth = 1.1; c.beginPath(); for (var i = 0; i < 8; i++) { var a = i * Math.PI / 4; c.lineTo(8.2 * Math.cos(a - .17), 8.2 * Math.sin(a - .17)); c.lineTo(8.2 * Math.cos(a + .17), 8.2 * Math.sin(a + .17)); c.lineTo(6 * Math.cos(a + .27), 6 * Math.sin(a + .27)); c.lineTo(6 * Math.cos(a + .52), 6 * Math.sin(a + .52)); } c.closePath(); c.stroke(); c.beginPath(); c.arc(0, 0, 2.7, 0, 7); c.stroke(); } } }
                    Entry { name: "Power"; onUsed: box.power = !box.power
                        Canvas { x: 15 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 18 * menu.u; height: width; onPaint: { var c = getContext("2d"), k = width / 18; c.scale(k, k); c.strokeStyle = "#fff"; c.lineWidth = 1.3; c.beginPath(); c.arc(9, 10, 6.6, -Math.PI / 2 + .62, 1.5 * Math.PI - .62); c.stroke(); c.beginPath(); c.moveTo(9, 1.6); c.lineTo(9, 8.4); c.stroke(); } } }
                }
            }
            Rectangle {
                visible: box.power
                x: 4 * menu.u; y: parent.height - 48 * menu.u - height
                width: 180 * menu.u; height: acts.height + 12 * menu.u; color: "#2b2b2b"; border { width: 1; color: "#555555" }
                Column {
                    id: acts
                    y: 6 * menu.u; width: parent.width
                    Repeater {
                        model: [{name: "Lock", act: "lock"}, {name: "Sign out", act: "out"}, {name: "Sleep", act: "sleep"}, {name: "Shut down", act: "off"}, {name: "Restart", act: "restart"}]
                        Item {
                            width: acts.width; height: 34 * menu.u
                            Rectangle { anchors.fill: parent; anchors.margins: 1; color: "#ffffff"; opacity: pa.containsMouse ? .14 : 0 }
                            Label { x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.name }
                            MouseArea { id: pa; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                        }
                    }
                }
            }
        }

        Rectangle {   // the search
            anchors.fill: parent
            visible: menu.finding
            color: "#f3f3f3"
            border { width: 1; color: "#9a9a9a" }
            readonly property var one: hits.model.length ? hits.model[Math.max(0, hits.currentIndex)] : null
            id: page
            Rectangle { width: parent.width; height: 44 * menu.u; color: "#1f2226"; Label { x: 18 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: "Apps"; font.weight: Font.DemiBold } Rectangle { x: 18 * menu.u; width: 32 * menu.u; height: 3 * menu.u; y: parent.height - height; color: "#76b9ed" } }
            Item {   // nothing typed yet
                visible: !search.text
                anchors.fill: parent
                Label { x: 20 * menu.u; y: 62 * menu.u; text: "Top apps"; color: "#1b1b1b"; font.weight: Font.DemiBold }
                Row {
                    x: 16 * menu.u; y: 92 * menu.u; spacing: 6 * menu.u
                    Repeater {
                        model: apps.pick(["org.kde.dolphin", "org.kde.falkon", "org.kde.kwrite", "org.kde.kcalc", "org.kde.kolourpaint"])
                        Rectangle {
                            width: 116 * menu.u; height: 104 * menu.u; color: sa.containsMouse ? "#dfe9f3" : "#ffffff"
                            Pic { anchors.horizontalCenter: parent.horizontalCenter; y: 18 * menu.u; width: 40 * menu.u; source: modelData.icon }
                            Label { width: parent.width; y: 72 * menu.u; horizontalAlignment: Text.AlignHCenter; text: modelData.name; color: "#1b1b1b"; font.pixelSize: 12 * menu.u }
                            MouseArea { id: sa; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                        }
                    }
                }
            }
            Label { visible: !!search.text; x: 16 * menu.u; y: 56 * menu.u; text: hits.count ? "Best match" : "Nothing found for \u201c" + search.text + "\u201d"; color: "#1b1b1b"; font.weight: Font.DemiBold }
            ListView {
                id: hits
                x: 8 * menu.u; y: 82 * menu.u; width: 290 * menu.u; height: parent.height - 140 * menu.u
                clip: true; boundsBehavior: Flickable.StopAtBounds
                model: search.text ? apps.search(search.text) : []
                delegate: Item {
                    width: hits.width; height: (index ? 38 : 62) * menu.u
                    Rectangle { anchors.fill: parent; color: parent.ListView.isCurrentItem ? "#cfe4f7" : ha.containsMouse ? "#e4e4e4" : "transparent" }
                    Pic { x: 10 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: (index ? 22 : 38) * menu.u; source: modelData.icon }
                    Column { x: (index ? 44 : 60) * menu.u; anchors.verticalCenter: parent.verticalCenter; Label { text: modelData.name; color: "#1b1b1b"; font.weight: index ? Font.Normal : Font.DemiBold } Label { visible: !index; text: "App"; color: "#5f5f5f"; font.pixelSize: 12 * menu.u } }
                    MouseArea { id: ha; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                }
            }
            Rectangle {
                visible: !!search.text && !!page.one
                x: 306 * menu.u; y: 56 * menu.u; width: parent.width - x - 10 * menu.u; height: parent.height - 114 * menu.u; color: "#ffffff"
                Pic { anchors.horizontalCenter: parent.horizontalCenter; y: 34 * menu.u; width: 64 * menu.u; source: page.one ? page.one.icon : "" }
                Label { width: parent.width; y: 110 * menu.u; horizontalAlignment: Text.AlignHCenter; text: page.one ? page.one.name : ""; color: "#1b1b1b"; font.pixelSize: 19 * menu.u }
                Label { width: parent.width; y: 138 * menu.u; horizontalAlignment: Text.AlignHCenter; text: "App"; color: "#5f5f5f" }
                Rectangle { y: 174 * menu.u; width: parent.width; height: 1; color: "#e2e2e2" }
                Rectangle {
                    y: 182 * menu.u; width: parent.width; height: 38 * menu.u; color: oa.containsMouse ? "#e4eef8" : "transparent"
                    Label { x: 24 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: "Open"; color: "#1b1b1b" }
                    MouseArea { id: oa; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(page.one) }
                }
            }
            Rectangle {   // where the words appear
                anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                height: 44 * menu.u; color: "#ffffff"; border { width: 2; color: menu.accent }
                Lens { x: 14 * menu.u; anchors.verticalCenter: parent.verticalCenter }
            }
        }
        TextInput {
            id: search
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; leftMargin: 44 * menu.u; rightMargin: 14 * menu.u; bottomMargin: 12 * menu.u }
            opacity: menu.finding ? 1 : 0
            height: 22 * menu.u
            enabled: true
            font { family: "Meridian UI"; pixelSize: 15 * menu.u }
            color: "#000000"; clip: true; focus: true; selectByMouse: menu.finding
            onTextChanged: hits.currentIndex = 0
            Keys.onUpPressed: hits.decrementCurrentIndex()
            Keys.onDownPressed: hits.incrementCurrentIndex()
            Keys.onEscapePressed: text ? text = "" : menu.visible = false
            onAccepted: { var a = text ? hits.model[hits.currentIndex] : null; if (a) menu.start(a); }
        }
        MouseArea { visible: !menu.finding; anchors { fill: search } onClicked: {} }   // its place belongs to the tiles
    }
}
