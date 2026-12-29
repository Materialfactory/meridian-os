// Grey menus that open to the side, with the name along the edge; and the Run and Shut Down windows
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore

Popup {
    id: menu
    readonly property real u: root.u
    readonly property string face: "Meridian Pixel"
    readonly property int size: 12 * u
    property var chain: []      // one entry for each open level: {items, y, from}
    left: screen.x
    top: screen.y + screen.height - root.height - box.height + 2
    onOpened: chain = [{items: first, y: 0, from: -1}]
    function start(a) { visible = false; apps.go(a); }

    readonly property var first: [{name: "Get Programs", icon: "org.kde.discover", id: "org.kde.discover"}, {},
        {name: "Programs", icon: "folder", sub: "programs"}, {name: "Favorites", icon: "folder-documents", sub: "favorites"}, {name: "Documents", icon: "folder-documents", sub: "documents"},
        {name: "Settings", icon: "systemsettings", sub: "settings"}, {name: "Find", icon: "org.kde.plasma-systemmonitor", sub: "find"}, {name: "Help", icon: "text-plain", id: "meridian-about"},
        {name: "Run...", icon: "org.kde.konsole", ask: "run"}, {}, {name: "Log Off " + apps.userName + "...", icon: "user-home", act: "out"}, {name: "Shut Down...", icon: "computer", ask: "off"}]
    function contents(m) {
        if (m.path) return apps.group(m.path);
        if (m.sub === "programs") return apps.group("/").concat([{}], apps.pick(["org.kde.falkon", "org.kde.konsole", "org.kde.dolphin"]));
        if (m.sub === "favorites") return apps.pick(["meridian-mixer", "org.kde.falkon", "org.kde.kolourpaint", "org.kde.kcalc"]);
        if (m.sub === "documents") return [{name: "My Documents", icon: "folder-documents", place: "DOCUMENTS"}, {}, {name: "Downloads", icon: "folder-downloads", place: "DOWNLOAD"}, {name: "Music", icon: "folder-music", place: "MUSIC"}, {name: "Pictures", icon: "folder-pictures", place: "PICTURES"}];
        if (m.sub === "settings") return [{name: "Control Panel", icon: "systemsettings", id: "systemsettings"}, {name: "Printers", icon: "folder", cmd: "systemsettings kcm_printer_manager"}, {}, {name: "Themes...", icon: "meridian-mixer", id: "meridian-mixer"}, {name: "Display...", icon: "user-desktop", cmd: "systemsettings kcm_kscreen"}];
        if (m.sub === "find") return [{name: "Files or Folders...", icon: "folder", cmd: "dolphin --new-window baloosearch:/"}, {name: "On the Internet...", icon: "org.kde.falkon", id: "org.kde.falkon"}];
        return [];
    }
    function enter(level, m, y) {   // the mouse stands on an entry
        if (chain[level] && chain[level].on === m && chain.length > level + 1) return;
        var c = chain.slice(0, level + 1);
        c[level] = Object.assign({}, c[level], {on: m});
        if (m.sub || m.path) c.push({items: contents(m), y: y, from: level});
        chain = c;
    }
    function click(m) {
        if (m.sub || m.path) return;
        if (m.ask) { visible = false; ask.what = m.ask; ask.show(); }
        else start(m);
    }

    component Word: Text { color: "#000"; font { family: menu.face; pixelSize: menu.size } renderType: Text.NativeRendering }

    mainItem: Item {
        id: box
        width: Math.min(menu.screen.width, 860 * menu.u)
        height: Math.min(menu.screen.height - root.height, 620 * menu.u)
        focus: true
        Keys.onEscapePressed: menu.visible = false
        MouseArea { anchors.fill: parent; onClicked: menu.visible = false }   // beside the menus
        Repeater {
            id: levels
            model: menu.chain.length
            Bevel {
                id: sheet
                readonly property int level: index
                readonly property var here: menu.chain[index] || ({items: []})
                readonly property bool main: level === 0
                readonly property Item before: level > 0 ? levels.itemAt(level - 1) : null
                x: main ? 2 * menu.u : before ? before.x + before.width - 4 : 0
                y: main ? box.height - height : Math.max(0, Math.min(box.height - height, here.y - 3))
                z: level
                width: Math.max((main ? 164 : 120) * menu.u, inside.widest) + (main ? 24 * menu.u : 0) + 6
                height: inside.height + 6
                Rectangle {   // along the edge
                    visible: sheet.main
                    x: 3; y: 3; width: 21 * menu.u; height: parent.height - 6
                    gradient: Gradient { GradientStop { position: 0; color: "#1084d0" } GradientStop { position: 1; color: "#000080" } }
                    Text {
                        rotation: -90; transformOrigin: Item.TopLeft
                        x: (parent.width - height) / 2; y: parent.height - 6 * menu.u
                        textFormat: Text.StyledText; text: "<b>Meridian</b><font color='#c0dcf0'>98</font>"; color: "#ffffff"
                        font { family: "Liberation Sans"; pixelSize: 17 * menu.u }
                    }
                }
                Column {
                    id: inside
                    x: sheet.main ? 24 * menu.u : 3; y: 3
                    width: parent.width - x - 3
                    property real widest: 0
                    Repeater {
                        model: sheet.here.items
                        Item {
                            id: line
                            readonly property bool gap: !modelData.name
                            readonly property bool on: a1.containsMouse || sheet.here.on === modelData
                            readonly property int icon: (sheet.main ? 24 : 16) * menu.u
                            width: inside.width
                            height: gap ? 9 * menu.u : (sheet.main ? 32 : 20) * menu.u
                            Rectangle { visible: line.gap; x: 2; y: 4 * menu.u; width: parent.width - 4; height: 1; color: "#808080" }
                            Rectangle { visible: line.gap; x: 2; y: 4 * menu.u + 1; width: parent.width - 4; height: 1; color: "#ffffff" }
                            Rectangle { visible: !line.gap && line.on; anchors.fill: parent; color: "#000080" }
                            PlasmaCore.IconItem { visible: !line.gap; x: 5 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: line.icon; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.path ? "folder" : modelData.icon || "" }
                            Word { id: t; visible: !line.gap; x: line.icon + 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData.name || ""; color: line.on ? "#fff" : "#000"; Component.onCompleted: inside.widest = Math.max(inside.widest, x + width + 30 * menu.u) }
                            Canvas {
                                visible: !!(modelData.sub || modelData.path)
                                anchors { right: parent.right; rightMargin: 8 * menu.u; verticalCenter: parent.verticalCenter }
                                width: 4 * menu.u; height: 7 * menu.u
                                readonly property color ink: line.on ? "#fff" : "#000"
                                onInkChanged: requestPaint()
                                onPaint: { var c = getContext("2d"); c.reset(); c.fillStyle = ink; c.moveTo(0, 0); c.lineTo(width, height / 2); c.lineTo(0, height); c.fill(); }
                            }
                            MouseArea { id: a1; anchors.fill: parent; hoverEnabled: true; enabled: !line.gap; onEntered: menu.enter(sheet.level, modelData, sheet.y + inside.y + line.y); onClicked: menu.click(modelData) }
                        }
                    }
                }
            }
        }
    }

    property Popup ask: Popup {
        id: ask
        property string what: "off"
        property int choice: 0
        hideOnWindowDeactivate: false
        left: screen.x + (screen.width - card.width) / 2
        top: what === "off" ? screen.y + (screen.height - card.height) * .42 : screen.y + screen.height - root.height - card.height - 12
        onOpened: { choice = 0; order.text = ""; if (what === "run") order.forceActiveFocus(); else card.forceActiveFocus(); }
        function done() {
            visible = false;
            if (what === "run") { if (order.text.trim()) apps.run(/^\w+:\/|^www\./.test(order.text.trim()) ? "xdg-open '" + order.text.trim().replace(/'/g, "") + "'" : order.text.trim() + " &"); }
            else apps.go({act: ["off", "restart", "sleep"][choice], now: true});
        }
        mainItem: Bevel {
            id: card
            width: (ask.what === "off" ? 330 : 350) * menu.u
            height: (ask.what === "off" ? 196 : 160) * menu.u
            focus: true
            Keys.onEscapePressed: ask.visible = false
            Keys.onReturnPressed: ask.done()
            Rectangle {
                x: 3; y: 3; width: parent.width - 6; height: 18 * menu.u
                gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#000080" } GradientStop { position: 1; color: "#1084d0" } }
                Word { x: 5 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: ask.what === "off" ? "Shut Down Meridian" : "Run"; color: "#fff"; font.bold: true }
                Bevel { anchors { right: parent.right; rightMargin: 2; verticalCenter: parent.verticalCenter } width: 16 * menu.u; height: 14 * menu.u; Word { anchors.centerIn: parent; text: "\u00d7"; font.bold: true } MouseArea { anchors.fill: parent; onClicked: ask.visible = false } }
            }
            PlasmaCore.IconItem { x: 14 * menu.u; y: 36 * menu.u; width: 32 * menu.u; height: width; usesPlasmaTheme: false; source: ask.what === "off" ? "computer" : "org.kde.konsole" }
            Word { x: 62 * menu.u; y: 38 * menu.u; width: parent.width - 80 * menu.u; wrapMode: Text.Wrap; text: ask.what === "off" ? "What do you want the computer to do?" : "Type the name of a program, folder, or Internet address, and Meridian will open it for you." }
            Column {
                visible: ask.what === "off"
                x: 62 * menu.u; y: 62 * menu.u; spacing: 7 * menu.u
                Repeater {
                    model: ["Shut down", "Restart", "Stand by"]
                    Item {
                        width: 200 * menu.u; height: 16 * menu.u
                        Rectangle { width: 12 * menu.u; height: width; radius: width / 2; anchors.verticalCenter: parent.verticalCenter; color: "#fff"; border { width: 1; color: "#404040" } Rectangle { visible: ask.choice === index; anchors.centerIn: parent; width: 4 * menu.u; height: width; radius: width / 2; color: "#000" } }
                        Word { x: 20 * menu.u; anchors.verticalCenter: parent.verticalCenter; text: modelData }
                        MouseArea { anchors.fill: parent; onClicked: ask.choice = index }
                    }
                }
            }
            Word { visible: ask.what === "run"; x: 14 * menu.u; y: 90 * menu.u; text: "Open:" }
            Bevel {
                visible: ask.what === "run"
                sunken: true; color: "#fff"
                x: 62 * menu.u; y: 84 * menu.u; width: parent.width - 78 * menu.u; height: 24 * menu.u
                TextInput { id: order; anchors { left: parent.left; right: parent.right; margins: 5 * menu.u; verticalCenter: parent.verticalCenter } clip: true; selectByMouse: true; color: "#000"; font { family: menu.face; pixelSize: menu.size } onAccepted: ask.done(); Keys.onEscapePressed: ask.visible = false }
            }
            Row {
                anchors { right: parent.right; bottom: parent.bottom; margins: 14 * menu.u }
                spacing: 7 * menu.u
                Repeater {
                    model: ["OK", "Cancel"]
                    Bevel { width: 76 * menu.u; height: 24 * menu.u; sunken: a2.pressed; Word { anchors.centerIn: parent; text: modelData } MouseArea { id: a2; anchors.fill: parent; onClicked: index ? ask.visible = false : ask.done() } }
                }
            }
        }
    }
}
