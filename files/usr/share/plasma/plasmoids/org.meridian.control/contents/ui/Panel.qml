// The panel of the Control Center
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore

Popup {
    id: menu
    glass: root.glass
    readonly property real u: root.u * Math.min(1, (screen.height - root.height - 40 * root.u) / (520 * root.u))
    readonly property bool dark: root.dark
    readonly property color ink: dark ? "#f2f6ff" : "#14213d"
    readonly property color dim: dark ? (glass ? "#c6d2ec" : "#a9b9da") : glass ? "#33436a" : "#4b5c80"
    readonly property color accent: dark ? "#4d8dff" : "#2f6bf2"
    readonly property color over: dark ? "#9cbcff" : "#ffffff"
    property bool night
    property bool asked: false   // a change of light and dark is on its way
    // above its button, and never out of the screen
    property point at: Qt.point(0, 0)
    left: Math.max(screen.x + 12 * u, Math.min(screen.x + screen.width - box.width - 12 * u, at.x + root.width / 2 - box.width / 2))
    top: screen.y + screen.height - root.height - box.height - 24 * u
    onOpened: { at = root.mapToGlobal(0, 0); asked = false; look.connectSource("kreadconfig5 --file kwinrc --group NightColor --key Active #" + Date.now()); box.forceActiveFocus(); }
    function start(cmd) { visible = false; root.run(cmd); }
    function kcm(name) { start("systemsettings " + name); }

    component Label: Text { color: menu.ink; font { family: "Inter"; pixelSize: 13 * menu.u } renderType: Text.NativeRendering; elide: Text.ElideRight }
    readonly property var own: ({   // the pictures, as lines in 24 x 24
        "wifi": "M3 9.500a13 13 0 0 1 18 0M6.200 13a8.500 8.500 0 0 1 11.600 0M9.300 16.300a4 4 0 0 1 5.400 0M12 19.500v.01",
        "nowifi": "M3 9.500a13 13 0 0 1 6-3.200M13 6a13 13 0 0 1 8 3.500M6.200 13a8.500 8.500 0 0 1 4-2.200M9.300 16.300a4 4 0 0 1 5.400 0M12 19.500v.01M4 4l16 16",
        "cable": "M9 4h6v5H9ZM12 9v5M5 14h14M5 14v3M19 14v3M12 14v3M3 17h4v3H3ZM10 17h4v3h-4ZM17 17h4v3h-4Z",
        "blue": "M7 7.500l10 9L12 21V3l5 4.500-10 9",
        "bell": "M6 16V11a6 6 0 0 1 12 0v5l1.500 2h-15ZM10 21h4",
        "nobell": "M6 16V11a6 6 0 0 1 1-3.300M9.500 5.500A6 6 0 0 1 18 11v4M16 18H4.500L6 16M10 21h4M4 4l16 16",
        "sound": "M4 9.500h3.500L12 5.500v13l-4.500-4H4ZM15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a7.800 7.800 0 0 1 0 11",
        "mute": "M4 9.500h3.500L12 5.500v13l-4.500-4H4ZM16 9.500l5 5M21 9.500l-5 5",
        "fast": "M4.500 17a8.500 8.500 0 1 1 15 0M12 14l4-5",
        "save": "M5 19c0-9 5-13 14-14 0 9-4 14-11 13M5 19l7-7",
        "play": "M8 5.500v13l10.500-6.500Z", "pause": "M8.500 5.500v13M15.500 5.500v13", "before": "M18 6v12l-9-6ZM6 6v12", "after": "M6 6v12l9-6ZM18 6v12",
        "film": "M4 7h11v10H4ZM15 10.500l5-3v9l-5-3",
        "lock": "M6 11h12v9H6ZM8.500 11V8a3.500 3.500 0 0 1 7 0v3",
        "set": "M4 8h9M17 8h3M4 16h3M11 16h9M15 6a2 2 0 1 0 0 4 2 2 0 0 0 0-4M9 14a2 2 0 1 0 0 4 2 2 0 0 0 0-4",
        "moon": "M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5Z",
        "sun": "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M5 5l1.8 1.8M17.2 17.2 19 19M5 19l1.8-1.8M17.2 6.8 19 5",
        "bulb": "M9 18h6M10 21h4M8.5 15c0-2-2.5-3-2.5-6.500a6 6 0 0 1 12 0c0 3.500-2.500 4.500-2.500 6.500Z",
        "shot": "M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6",
        "layout": "M5 4h14a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1ZM12 4v16M12 12h8"
    })
    component Pic: Item {
        id: pic
        property string icon
        property color ink: menu.ink
        Image { anchors.fill: parent; visible: !!menu.own[pic.icon]; sourceSize { width: 64; height: 64 } smooth: true; mipmap: true
            source: visible ? "data:image/svg+xml;utf8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="' + menu.own[pic.icon] + '" fill="none" stroke="' + ("" + pic.ink) + '" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>') : "" }
    }
    component Tile: Rectangle {   // on or off; the small arrow opens its settings
        id: tile
        property bool on
        property string icon
        property string name
        property string state2: on ? "On" : "Off"
        property string page
        signal used()
        width: 168 * menu.u; height: 62 * menu.u; radius: 18 * menu.u
        opacity: enabled ? 1 : .5
        color: on ? menu.accent : menu.dark ? "#16ffffff" : "#b8ffffff"
        Rectangle { anchors.fill: parent; radius: parent.radius; color: "#ffffff"; opacity: ta.pressed ? .2 : ta.containsMouse ? .09 : 0 }
        Pic { x: 14 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 22 * menu.u; height: width; icon: tile.icon; ink: tile.on ? "#ffffff" : menu.ink }
        Column {
            x: 46 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: parent.width - x - (tile.page ? 30 : 10) * menu.u; spacing: 2 * menu.u
            Label { width: parent.width; text: tile.name; font.weight: Font.DemiBold; color: tile.on ? "#ffffff" : menu.ink }
            Label { width: parent.width; text: tile.state2; font.pixelSize: 11 * menu.u; color: tile.on ? "#e3ecff" : menu.dim }
        }
        MouseArea { id: ta; anchors.fill: parent; hoverEnabled: true; onClicked: tile.used(); Accessible.role: Accessible.Button; Accessible.name: tile.name + ", " + tile.state2 }
        Rectangle {
            visible: tile.page !== ""
            anchors { right: parent.right; rightMargin: 7 * menu.u; verticalCenter: parent.verticalCenter }
            width: 24 * menu.u; height: 40 * menu.u; radius: 10 * menu.u; color: tc.containsMouse ? "#30a9c6ff" : "transparent"
            Label { anchors.centerIn: parent; text: "›"; font.pixelSize: 20 * menu.u; color: tile.on ? "#ffffff" : menu.dim }
            MouseArea { id: tc; anchors.fill: parent; hoverEnabled: true; onClicked: menu.kcm(tile.page); Accessible.role: Accessible.Button; Accessible.name: tile.name + " settings" }
        }
    }
    component Slide: Item {
        id: slide
        property string icon
        property real value
        property real shown: sa.pressed ? held : value
        property real held
        property string name
        signal moved(real v)
        signal pressedIcon()
        width: 344 * menu.u; height: 44 * menu.u
        Rectangle {   // the track, filled up to the value
            id: track
            anchors.fill: parent; radius: 16 * menu.u; color: menu.dark ? "#16ffffff" : "#b8ffffff"
            Rectangle { width: Math.max(44 * menu.u, parent.width * slide.shown); height: parent.height; radius: parent.radius; color: menu.accent; opacity: slide.shown > 0 ? 1 : .45 }
        }
        Pic { z: 2; x: 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 21 * menu.u; height: width; icon: slide.icon; ink: "#ffffff" }
        Label { z: 2; anchors { right: parent.right; rightMargin: 14 * menu.u; verticalCenter: parent.verticalCenter } text: Math.round(slide.shown * 100) + " %"; font.pixelSize: 12 * menu.u; color: slide.shown > .87 ? "#ffffff" : menu.dim }
        MouseArea {
            id: sa
            anchors.fill: parent
            function at(x) { slide.held = Math.max(0, Math.min(1, x / width)); slide.moved(slide.held); }
            property bool icon: false
            onPressed: { icon = mouse.x < 40 * menu.u; slide.held = slide.value; if (!icon) at(mouse.x); }
            onPositionChanged: if (!icon) at(mouse.x)
            onClicked: if (icon) slide.pressedIcon()
            onWheel: slide.moved(Math.max(0, Math.min(1, slide.value + (wheel.angleDelta.y > 0 ? .05 : -.05))))
            Accessible.role: Accessible.Slider; Accessible.name: slide.name
        }
    }
    component Small: Rectangle {
        id: small
        property string icon
        property string tip
        signal used()
        width: 38 * menu.u; height: width; radius: 12 * menu.u
        color: sb.containsMouse ? (menu.dark ? "#30a9c6ff" : "#ffffff") : menu.dark ? "#14ffffff" : "#90ffffff"
        Pic { anchors.centerIn: parent; width: 19 * menu.u; height: width; icon: small.icon }
        MouseArea { id: sb; anchors.fill: parent; hoverEnabled: true; onClicked: small.used(); Accessible.role: Accessible.Button; Accessible.name: small.tip }
    }

    mainItem: Item {
        id: box
        width: 384 * menu.u; height: all.height + 40 * menu.u
        focus: true
        Keys.onEscapePressed: menu.visible = false
        Loader { id: net; source: "Net.qml" }
        Loader { id: blue; source: "Blue.qml" }
        Loader { id: sound; source: "Sound.qml" }
        Loader { id: power; source: "Power.qml" }
        Loader { id: quiet; source: "Quiet.qml" }
        Loader { id: music; source: "Music.qml" }
        PlasmaCore.DataSource { id: look; engine: "executable"; onNewData: { menu.night = data.stdout.trim() === "true"; disconnectSource(sourceName); } }

        Rectangle { visible: !menu.glass; anchors.fill: parent; radius: 26 * menu.u; color: menu.dark ? "#0f1836" : "#e4eefc"; border { width: 1; color: menu.dark ? "#4a7fa8ff" : "#ffffff" } }
        Column {
            id: all
            x: 20 * menu.u; y: 20 * menu.u; width: 344 * menu.u; spacing: 12 * menu.u
            Label { text: "Control Center"; font { pixelSize: 19 * menu.u; weight: Font.DemiBold } }
            Grid {
                columns: 2; spacing: 8 * menu.u
                Tile {
                    readonly property var n: net.item
                    enabled: !!n && (n.can || n.wired)
                    on: !!n && (n.on || n.wired)
                    icon: n && n.wired ? "cable" : on ? "wifi" : "nowifi"
                    name: n && n.wired ? "Network" : "Wi-Fi"
                    state2: !n || !n.there && !n.wired ? "Not available" : n.wired ? n.name || "Cable" : on ? n.name || "Not connected" : "Off"
                    page: "kcm_networkmanagement"
                    onUsed: n.wired ? menu.kcm(page) : n.set(!n.on)
                }
                Tile {
                    readonly property var b: blue.item
                    enabled: !!b && b.there; on: enabled && b.on
                    icon: "blue"; name: "Bluetooth"; page: "kcm_bluetooth"
                    state2: !enabled ? "Not available" : on ? b.name || "On" : "Off"
                    onUsed: b.set(!on)
                }
                Tile { enabled: !!quiet.item; on: enabled && quiet.item.on; icon: on ? "nobell" : "bell"; name: "Do not disturb"; state2: on ? "No messages" : "Off"; onUsed: quiet.item.set(!on) }
                Tile {
                    on: menu.night; icon: "bulb"; name: "Night light"; state2: on ? "Warm colours" : "Off"; page: "kcm_nightcolor"
                    onUsed: {
                        menu.night = !menu.night;
                        root.run("/usr/libexec/meridian-night-light " + menu.night);
                    }
                }
                Tile { on: menu.dark; enabled: !menu.asked; icon: on ? "moon" : "sun"; name: "Dark mode"; state2: menu.asked ? "Changing…" : on ? "On" : "Off"; onUsed: { menu.asked = true; root.run("meridian-mixer --mode " + (menu.dark ? "light" : "dark")); back.restart(); } }
                Tile {
                    readonly property var p: power.item
                    readonly property bool modes: !!p && p.profiles.length > 1
                    on: modes && p.profile !== "balanced"
                    icon: !modes ? "shot" : p.profile === "power-saver" ? "save" : "fast"
                    name: modes ? "Power" : "Screenshot"
                    state2: !modes ? "Take a picture" : p.profile === "performance" ? "Fast" : p.profile === "power-saver" ? "Saving" : "Balanced"
                    onUsed: modes ? p.next() : menu.start("sleep 0.4; spectacle -r")
                }
            }
            Slide {
                readonly property var s: sound.item
                visible: !!s && s.there; name: "Sound"
                icon: !s || s.muted || s.value <= 0 ? "mute" : "sound"
                value: s && !s.muted ? s.value : 0
                onMoved: s.set(v)
                onPressedIcon: s.mute()
            }
            Slide { visible: !!power.item && power.item.bright; name: "Brightness"; icon: "sun"; value: power.item ? power.item.value : 0; onMoved: power.item.set(v) }
            Rectangle {   // what is playing
                readonly property var m: music.item
                visible: !!m && m.there
                width: parent.width; height: 64 * menu.u; radius: 18 * menu.u; color: menu.dark ? "#16ffffff" : "#b8ffffff"
                PlasmaCore.IconItem { visible: pic.status !== Image.Ready; x: 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 40 * menu.u; height: width; source: "audio-x-generic"; usesPlasmaTheme: false }
                Image { id: pic; x: 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 40 * menu.u; height: width; source: parent.m ? parent.m.art : ""; fillMode: Image.PreserveAspectCrop; asynchronous: true; sourceSize.width: 96 }
                Column {
                    x: 64 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 150 * menu.u; spacing: 2 * menu.u
                    Label { width: parent.width; text: parent.parent.m ? parent.parent.m.title : ""; font.weight: Font.DemiBold }
                    Label { width: parent.width; text: parent.parent.m ? parent.parent.m.artist : ""; font.pixelSize: 11 * menu.u; color: menu.dim }
                }
                Row {
                    anchors { right: parent.right; rightMargin: 10 * menu.u; verticalCenter: parent.verticalCenter } spacing: 2 * menu.u
                    Small { color: "transparent"; icon: "before"; tip: "Previous"; onUsed: music.item.act("Previous") }
                    Small { color: "transparent"; icon: music.item && music.item.playing ? "pause" : "play"; tip: "Play or pause"; onUsed: music.item.act("PlayPause") }
                    Small { color: "transparent"; icon: "after"; tip: "Next"; onUsed: music.item.act("Next") }
                }
            }
            Item {
                width: parent.width; height: 38 * menu.u
                Label {
                    readonly property var p: power.item
                    anchors.verticalCenter: parent.verticalCenter; color: menu.dim
                    text: p && p.battery ? "Battery " + p.percent + " %" + (p.plugged ? ", plugged in" : "") : Qt.formatDate(new Date(), "dddd, d MMMM")
                }
                Row {
                    anchors.right: parent.right; spacing: 8 * menu.u
                    Small { icon: "layout"; tip: "Window layouts"; onUsed: menu.start("sleep 0.2; qdbus org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut 'Meridian layouts'") }
                    Small { icon: "film"; tip: "Record the screen, or stop it"; onUsed: menu.start("meridian-recorder --toggle >/dev/null 2>&1") }
                    Small { icon: "lock"; tip: "Lock"; onUsed: menu.start("loginctl lock-session") }
                    Small { icon: "set"; tip: "Settings"; onUsed: menu.start("systemsettings") }
                }
            }
        }
        Timer { id: back; interval: 15000; onTriggered: menu.asked = false }
        Connections { target: root; function onDarkChanged() { menu.asked = false; } }
    }
}
