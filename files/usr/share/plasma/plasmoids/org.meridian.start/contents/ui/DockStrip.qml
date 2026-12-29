// The plate and the pictures on it (see Dock.qml)
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore

Item {
    id: strip
    property real mouse: -1        // where it is, measured on the dock at rest
    property real k: 0             // how far the pictures have grown
    property int down: -1
    // the middle and size of every place
    readonly property var spots: {
        var n = dock.count, s = dock.size, g = dock.gap, out = [], rest = [], x = 10 * root.u, i;
        for (i = 0; i < n; i++) { if (i === n - 2) x += dock.seam; rest.push(x + s / 2); x += s + g; }
        var sizes = rest.map(function (c) { var d = Math.abs(c - strip.mouse) / (s * 2.6); return s * (1 + (strip.mouse >= 0 && d < 1 ? .72 * strip.k * Math.pow(Math.cos(d * Math.PI / 2), 2) : 0)); });
        var extra = sizes.reduce(function (a, b) { return a + b - s; }, 0), before = 0;
        // the picture under the mouse stays under it
        var share = strip.mouse < 0 ? .5 : Math.max(0, Math.min(1, strip.mouse / Math.max(1, dock.implicitWidth)));
        x = 10 * root.u - extra * share;
        for (i = 0; i < n; i++) { if (i === n - 2) x += dock.seam; out.push({c: x + sizes[i] / 2, s: sizes[i]}); x += sizes[i] + g; }
        out.from = -extra * share; out.wide = dock.implicitWidth + extra;
        return out;
    }
    function hit(x) {
        for (var i = 0; i < spots.length; i++) if (Math.abs(x - spots[i].c) <= spots[i].s / 2 + dock.gap / 2) return i;
        return -1;
    }
    readonly property int hot: k > 0 && mouse >= 0 ? hit(mouse) : -1
    function nameOf(i) {
        for (var f = 0; f < dock.fixed.length; f++) if (dock.fixed[f].slot === i) return dock.fixed[f].name;
        var t = things.itemAt(i > 1 ? i - 1 : i);
        return t ? t.name : "";
    }
    Rectangle {
        x: strip.spots.from; width: strip.spots.wide; height: dock.high
        anchors { bottom: parent.bottom; bottomMargin: dock.low }
        radius: 19 * root.u
        color: "#a6eef1f5"
        border { width: 1; color: "#40000000" }
        Rectangle { anchors { fill: parent; margins: 1 } radius: parent.radius - 1; color: "transparent"; border { width: 1; color: "#90ffffff" } }
    }
    Rectangle { readonly property int n: dock.count - 2; x: strip.spots[n].c - strip.spots[n].s / 2 - dock.gap / 2 - dock.seam / 2; width: 1; height: dock.size * .8; anchors { bottom: parent.bottom; bottomMargin: dock.low + dock.high * .16 } color: "#50000000" }
    component Picture: PlasmaCore.IconItem {
        property int slot: 0
        readonly property var spot: strip.spots[slot] || {c: 0, s: 1}
        x: spot.c - width / 2; width: spot.s; height: width
        anchors { bottom: parent.bottom; bottomMargin: dock.low + 9 * root.u + lift }
        property real lift: 0
        usesPlasmaTheme: false
        animated: false
        roundToIconSize: false
        opacity: strip.down === slot ? .65 : 1
    }
    Repeater {
        id: things
        model: tasks
        Item {
            id: thing
            readonly property int slot: index > 0 ? index + 1 : 0
            readonly property string name: apps.known[String(model.AppId).replace(/\.desktop$/, "")] || model.AppName || model.display || ""
            readonly property bool busy: model.IsStartup === true
            anchors.fill: parent
            Picture {
                slot: thing.slot; source: model.decoration
                SequentialAnimation on lift { running: thing.busy; loops: Animation.Infinite; alwaysRunToEnd: true
                    NumberAnimation { to: 20 * root.u; duration: 260; easing.type: Easing.OutQuad } NumberAnimation { to: 0; duration: 260; easing.type: Easing.InQuad } }
            }
            Rectangle { visible: model.IsWindow === true || model.IsGroupParent === true; readonly property var spot: strip.spots[thing.slot] || {c: 0}; x: spot.c - width / 2; width: 4 * root.u; height: width; radius: width / 2; color: "#b0000000"; anchors { bottom: parent.bottom; bottomMargin: dock.low + 3 * root.u } }
        }
    }
    Repeater { model: dock.fixed; Picture { slot: modelData.slot; source: modelData.icon } }
    Rectangle {   // the name above
        visible: strip.hot >= 0 && strip.k > .6
        readonly property var spot: strip.spots[Math.max(0, strip.hot)]
        x: spot.c - width / 2; width: tag.implicitWidth + 22 * root.u; height: 27 * root.u; radius: 6 * root.u
        anchors { bottom: parent.bottom; bottomMargin: dock.low + 20 * root.u + spot.s }
        color: "#f4eceef1"; border { width: 1; color: "#60000000" }
        Text { id: tag; anchors.centerIn: parent; text: strip.hot >= 0 ? strip.nameOf(strip.hot) : ""; color: "#1c1c1e"; font { family: "Inter"; pixelSize: 13 * root.u } renderType: Text.NativeRendering }
    }
}
