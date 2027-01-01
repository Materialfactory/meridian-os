// Window layouts, Meta+Z: choose a place for the window in front; then every empty place offers the other open windows
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.kwin 2.0

Item {
    id: root
    // places in twelfths of the free part of the screen: x, y, width, height
    readonly property var layouts: [[[0, 0, 6, 12], [6, 0, 6, 12]], [[0, 0, 8, 12], [8, 0, 4, 12]], [[0, 0, 4, 12], [4, 0, 4, 12], [8, 0, 4, 12]],
                                    [[0, 0, 6, 12], [6, 0, 6, 6], [6, 6, 6, 6]], [[0, 0, 6, 6], [6, 0, 6, 6], [0, 6, 6, 6], [6, 6, 6, 6]], [[0, 0, 3, 12], [3, 0, 6, 12], [9, 0, 3, 12]]]
    readonly property color back: PlasmaCore.Theme.backgroundColor
    readonly property bool dark: .3 * back.r + .59 * back.g + .11 * back.b < .5
    readonly property color ink: dark ? "#f2f6ff" : "#14213d"
    readonly property color ground: dark ? "#0f1836" : "#e4eefc"
    readonly property color accent: dark ? "#4d8dff" : "#2f6bf2"
    property var last: null       // the window in front
    property var placed: []
    property var rest: []         // places that are still empty
    property var others: []

    function good(c) { return !!c && c.normalWindow && (c.fullScreen || c.moveable && c.resizeable) && !c.skipTaskbar && !c.deleted; }
    function area(c) { return workspace.clientArea(KWin.MaximizeArea, c ? c.screen : workspace.activeScreen, workspace.currentDesktop); }
    function spot(p, c) {
        var a = area(c), g = Math.round(PlasmaCore.Units.gridUnit / 2), x = a.x + Math.round(a.width * p[0] / 12), y = a.y + Math.round(a.height * p[1] / 12);
        var r = a.x + Math.round(a.width * (p[0] + p[2]) / 12), b = a.y + Math.round(a.height * (p[1] + p[3]) / 12);
        return Qt.rect(x + (p[0] ? g / 2 : g), y + (p[1] ? g / 2 : g), r - x - (p[0] ? g / 2 : g) - (p[0] + p[2] < 12 ? g / 2 : g), b - y - (p[1] ? g / 2 : g) - (p[1] + p[3] < 12 ? g / 2 : g));
    }
    function put(c, p) {
        c.minimized = false;
        if (c.fullScreen) c.fullScreen = false;
        c.setMaximize(false, false);
        c.frameGeometry = spot(p, last);
        placed = placed.concat([c]);
        workspace.activeClient = c;
    }
    function open() {
        fill.up = false;
        if (pick.up) { pick.up = false; return; }
        if (good(workspace.activeClient)) last = workspace.activeClient;
        if (!good(last) || last.minimized) last = null;
        var a = area(last);
        pick.up = true;
        pick.item.x = a.x + (a.width - pick.item.width) / 2;
        pick.item.y = a.y + (a.height - pick.item.height) / 3;
    }
    function choose(layout, n) {
        pick.up = false;
        if (!last) return;
        placed = [];
        put(last, layout[n]);
        rest = layout.filter(function (p, i) { return i !== n; });
        next();
    }
    function next() {
        var all = workspace.clientList(), o = [];   // not quite an array
        for (var i = all.length - 1; i >= 0; i--) {
            var c = all[i];
            if (good(c) && placed.indexOf(c) < 0 && (c.onAllDesktops || c.desktop === workspace.currentDesktop) && c.screen === last.screen) o.push(c);
        }
        others = o;
        if (!rest.length || !others.length) { fill.up = false; return; }
        var r = spot(rest[0], last);
        fill.up = false;
        fill.w = r.width; fill.h = r.height;
        fill.up = true;
        fill.item.x = r.x; fill.item.y = r.y;
    }
    Component.onCompleted: {
        KWin.registerShortcut("Meridian layouts", "Window layouts", "Meta+Z", function () { root.open(); });
        if (good(workspace.activeClient)) last = workspace.activeClient;
    }
    Connections {
        target: workspace
        function onClientActivated(c) { if (root.good(c)) { root.last = fill.up || pick.up ? root.last : c; if (pick.up && c !== root.last) pick.up = false; } }
        function onClientRemoved(c) { if (c === root.last) { root.last = null; pick.up = false; fill.up = false; } else if (fill.up) root.next(); }
        function onCurrentDesktopChanged() { pick.up = false; fill.up = false; }
    }

    component Label: Text { color: root.ink; font { family: "Inter"; pixelSize: Math.round(PlasmaCore.Units.gridUnit * .8) } elide: Text.ElideRight }
    component Close: Rectangle {
        signal used()
        width: 28; height: 28; radius: 9; color: xa.containsMouse ? "#40a9c6ff" : "transparent"
        Label { anchors.centerIn: parent; text: "×"; font.pixelSize: 20 }
        MouseArea { id: xa; anchors.fill: parent; hoverEnabled: true; onClicked: parent.used() }
    }

    // a new window every time: one that is shown again is not painted
    component Once: Loader { property bool up: false; active: up }
    Once { id: pick; sourceComponent: PlasmaCore.Dialog {
        visible: true
        location: PlasmaCore.Types.Floating
        flags: Qt.X11BypassWindowManagerHint | Qt.FramelessWindowHint
        backgroundHints: PlasmaCore.Dialog.NoBackground
        mainItem: Rectangle {
            width: 3 * 176 + 64; height: 344; radius: 26; color: root.ground; border { width: 1; color: root.dark ? "#4a7fa8ff" : "#ffffff" }
            Label { x: 24; y: 18; text: root.last ? "Where should this window go?" : "Open a window first"; font { pixelSize: 18; weight: Font.DemiBold } }
            Label { x: 24; y: 44; width: parent.width - 90; text: root.last ? root.last.caption : ""; opacity: .7 }
            Close { anchors { right: parent.right; top: parent.top; margins: 16 } onUsed: pick.up = false }
            Grid {
                x: 24; y: 76; columns: 3; spacing: 8
                Repeater {
                    model: root.layouts
                    Item {
                        id: one
                        readonly property var places: modelData
                        width: 176; height: 120
                        Repeater {
                            model: one.places
                            Rectangle {
                                x: modelData[0] * 176 / 12 + 3; y: modelData[1] * 10 + 3; width: modelData[2] * 176 / 12 - 6; height: modelData[3] * 10 - 6; radius: 9
                                color: pa.containsMouse ? root.accent : root.dark ? "#2a3a6e" : "#ffffff"
                                border { width: 1; color: root.dark ? "#507fa8ff" : "#b6c9ea" }
                                MouseArea { id: pa; anchors.fill: parent; hoverEnabled: true; enabled: !!root.last; onClicked: root.choose(one.places, index) }
                            }
                        }
                    }
                }
            }
        }
    } }
    Once { id: fill; property int w: 400; property int h: 400; sourceComponent: PlasmaCore.Dialog {
        visible: true
        location: PlasmaCore.Types.Floating
        flags: Qt.X11BypassWindowManagerHint | Qt.FramelessWindowHint
        backgroundHints: PlasmaCore.Dialog.NoBackground
        mainItem: Rectangle {
            width: fill.w; height: fill.h; radius: 18; color: root.ground; border { width: 2; color: root.accent }
            Label { x: 22; y: 18; text: "What goes here?"; font { pixelSize: 18; weight: Font.DemiBold } }
            Close { anchors { right: parent.right; top: parent.top; margins: 14 } onUsed: fill.up = false }
            Column {
                x: 16; y: 56; width: parent.width - 32; spacing: 6
                Repeater {
                    model: root.others.slice(0, Math.max(1, Math.floor((fill.h - 66) / 54)))
                    Rectangle {
                        width: parent.width; height: 48; radius: 13; color: oa.containsMouse ? root.accent : root.dark ? "#1b2750" : "#ffffff"
                        PlasmaCore.IconItem { x: 12; anchors.verticalCenter: parent.verticalCenter; width: 28; height: 28; source: modelData.icon; usesPlasmaTheme: false }
                        Label { x: 52; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 64; text: modelData.caption; color: oa.containsMouse ? "#ffffff" : root.ink }
                        MouseArea { id: oa; anchors.fill: parent; hoverEnabled: true; onClicked: { var c = modelData, p = root.rest[0]; root.rest = root.rest.slice(1); root.put(c, p); root.next(); } }
                    }
                }
            }
        }
    } }
}
