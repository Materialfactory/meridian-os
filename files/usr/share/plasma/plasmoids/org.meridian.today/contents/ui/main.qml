// The clock in the dock of 3.0. A click opens Today (Board.qml). The to-do list is kept in ~/.local/share/meridian/today.json, so it stays when the theme changes
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

Item {
    id: root
    readonly property color back: PlasmaCore.Theme.backgroundColor
    readonly property bool dark: .3 * back.r + .59 * back.g + .11 * back.b < .5
    readonly property bool glass: GraphicsInfo.api !== GraphicsInfo.Software   // blurring needs working 3D graphics
    readonly property real u: PlasmaCore.Units.gridUnit / 16
    readonly property bool open: board.item ? board.item.visible : false
    property double closed: 0
    property date now: new Date()
    property var todo: []          // [{t: text, d: done}]
    property bool read: false      // never write before the list was read
    // the focus timer goes on while the board is closed
    property int length: 25
    property double end: 0
    property real stood: 0          // milliseconds while it stands still
    readonly property bool going: end > 0
    readonly property real rest: going ? Math.max(0, end - now.getTime()) : stood || length * 60000

    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    Plasmoid.constraintHints: PlasmaCore.Types.CanFillArea
    Plasmoid.toolTipMainText: Qt.formatDate(now, "dddd, d MMMM yyyy")
    Plasmoid.toolTipSubText: going ? "Focus: " + clock(rest) + " left" : ""
    Plasmoid.onActivated: toggle()
    Layout.minimumWidth: Math.max(words.width, second.width) + 18 * u
    Layout.maximumWidth: Layout.minimumWidth
    onOpenChanged: if (!open) closed = Date.now()

    function clock(ms) { var s = Math.ceil(ms / 1000); return Math.floor(s / 60) + ":" + ("0" + s % 60).slice(-2); }
    function toggle() {
        board.active = true;
        if (!board.item) return;
        if (open) board.item.visible = false;
        else if (Date.now() - closed > 250) board.item.show();
    }
    function run(cmd) { shell.connectSource(cmd + "; : " + Date.now()); }
    function keep() {
        if (!read) return;
        todo = todo.slice();
        run("d=\"${XDG_DATA_HOME:-$HOME/.local/share}/meridian\"; mkdir -p \"$d\" && printf %s " + Qt.btoa(JSON.stringify(todo)) + " | base64 -d > \"$d/today.json.new\" && mv \"$d/today.json.new\" \"$d/today.json\"");
    }
    function focusOn() { now = new Date(); end = now.getTime() + rest; }
    function pause() { stood = rest; end = 0; }
    function reset() { end = 0; stood = 0; }

    PlasmaCore.DataSource { id: shell; engine: "executable"; onNewData: disconnectSource(sourceName) }
    PlasmaCore.DataSource {
        engine: "executable"
        connectedSources: ["cat \"${XDG_DATA_HOME:-$HOME/.local/share}/meridian/today.json\""]
        onNewData: {
            disconnectSource(sourceName);
            try { var l = JSON.parse(data.stdout); if (Array.isArray(l)) root.todo = l; } catch (e) { }
            root.read = true;
        }
    }
    Timer {
        interval: root.going || root.open ? 500 : 1000 * (60 - root.now.getSeconds()) + 50; running: true; repeat: true; triggeredOnStart: true
        onTriggered: {
            root.now = new Date();
            if (root.going && root.now.getTime() >= root.end) {
                root.reset();
                root.run("notify-send -a Today -i view-calendar 'Time is up' 'Well done. Take a short break.'; pw-play /usr/share/sounds/Oxygen-Im-Nudge.ogg");
            }
        }
    }
    PlasmaCore.DataSource { engine: "time"; connectedSources: ["Local"]; interval: 60000; intervalAlignment: PlasmaCore.Types.AlignToMinute; onNewData: root.now = new Date() }   // also right after the computer slept

    Loader { id: board; active: false; source: "Board.qml" }
    Rectangle { anchors.centerIn: parent; width: parent.width - 4 * root.u; height: 42 * root.u; radius: 11 * root.u; color: root.dark ? "#9cbcff" : "#3c62b8"; opacity: root.open ? .26 : mouse.containsMouse ? .16 : 0 }
    Column {
        anchors.centerIn: parent
        Text { id: words; anchors.horizontalCenter: parent.horizontalCenter; text: root.going ? root.clock(root.rest) : Qt.formatTime(root.now, Qt.locale().timeFormat(Locale.ShortFormat)); color: root.dark ? "#ffffff" : "#1b2b52"; font { family: "Inter"; pixelSize: 14 * root.u; weight: Font.Medium } renderType: Text.NativeRendering }
        Text { id: second; anchors.horizontalCenter: parent.horizontalCenter; text: root.going ? "Focus" : Qt.formatDate(root.now, "ddd d MMM"); color: words.color; font { family: "Inter"; pixelSize: 11 * root.u } renderType: Text.NativeRendering }
    }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; onPressed: root.toggle(); Accessible.role: Accessible.Button; Accessible.name: "Today, " + words.text }
}
