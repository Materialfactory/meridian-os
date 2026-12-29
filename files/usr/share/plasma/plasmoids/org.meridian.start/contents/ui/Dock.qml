// The dock: programs, what is running, a folder and the bin. Under the mouse a second window lies over it, in which the pictures grow.
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0
import org.kde.plasma.components 2.0 as Components
import org.kde.taskmanager 0.1 as TaskManager

Item {
    id: dock
    readonly property rect screen: Plasmoid.screenGeometry
    // smaller pictures when there are many
    readonly property real most: screen.width * .94
    readonly property int count: tasks.count + 3
    readonly property real size: Math.min(52 * root.u, (most - 60 * root.u) / count / 1.15)
    readonly property real gap: size * .15
    readonly property real high: size + 16 * root.u     // the plate
    readonly property real low: 5 * root.u              // below it
    readonly property real seam: 15 * root.u            // before the folder and the bin
    implicitWidth: count * (size + gap) - gap + seam + 20 * root.u
    property bool over: false                           // the second window is there
    property real grow: over ? 1 : 0
    Behavior on grow { NumberAnimation { duration: 130; easing.type: Easing.OutQuad } }

    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupApplications
        groupInline: false
        sortMode: TaskManager.TasksModel.SortManual
        launchInPlace: true
        separateLaunchers: false
        Component.onCompleted: { launcherList = Plasmoid.configuration.launchers; ready = true; }
        property bool ready: false
        onLauncherListChanged: if (ready) Plasmoid.configuration.launchers = launcherList
    }
    PlasmaCore.DataSource { id: bin; engine: "executable"; connectedSources: ["ls -A \"$HOME/.local/share/Trash/files\" 2>/dev/null | head -1"]; interval: 5000; property bool full: false; onNewData: full = data.stdout !== "" }

    // task number i stands at place i + 1, except the first; the list of all programs is second
    readonly property var fixed: [{slot: 1, name: "Launchpad", icon: "meridian-launchpad"}, {slot: tasks.count + 1, name: "Downloads", icon: "folder-downloads", place: "DOWNLOAD"}, {slot: tasks.count + 2, name: "Bin", icon: bin.full ? "user-trash-full" : "user-trash", place: "trash:/"}]

    property Component copy: Component { DockStrip {} }     // for the list of all programs, which covers the dock
    DockStrip { id: calm; anchors.fill: parent; visible: !lens.visible }
    MouseArea { anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton
        onPositionChanged: dock.come(mouse.x)
        onEntered: dock.come(mouseX)
        onClicked: dock.use(calm.hit(mouse.x), mouse.button, mouse.x)
    }
    function come(x) { big.mouse = x; area.away = 0; if (!lens.visible && !root.open) { area.been = false; lens.visible = true; } over = true; }
    function leave() { over = false; }
    onGrowChanged: if (grow === 0 && !over) { lens.visible = false; big.mouse = -1; }

    property var turn: ({})
    function use(slot, button, x) {
        if (slot < 0) return;
        for (var f = 0; f < fixed.length; f++) if (fixed[f].slot === slot) {
            if (button === Qt.RightButton && slot !== 1) { return; }
            leave();
            if (slot === 1) root.toggle(); else apps.go(fixed[f]);
            return;
        }
        var row = slot > 1 ? slot - 1 : slot, at = tasks.makeModelIndex(row), T = TaskManager.AbstractTasksModel;
        if (button === Qt.RightButton) { more.row = row; more.launcher = tasks.data(at, T.LauncherUrlWithoutIcon); more.running = !tasks.data(at, T.IsLauncher); more.kept = tasks.launcherPosition(more.launcher) >= 0; more.open(); return; }
        if (tasks.data(at, T.IsGroupParent)) {   // one window after the other
            var n = tasks.data(at, T.ChildCount), id = tasks.data(at, T.AppId);
            turn[id] = tasks.data(at, T.IsActive) ? ((turn[id] || 0) + 1) % n : (turn[id] || 0) % n;
            tasks.requestActivate(tasks.makeModelIndex(row, turn[id]));
        } else if (tasks.data(at, T.IsActive)) tasks.requestToggleMinimized(at);
        else tasks.requestActivate(at);
    }
    Components.ContextMenu {
        id: more
        property int row: 0
        property var launcher
        property bool running: false
        property bool kept: false
        visualParent: big
        placement: PlasmaCore.Types.TopPosedLeftAlignedPopup
        Components.MenuItem { text: "New Window"; onClicked: tasks.requestNewInstance(tasks.makeModelIndex(more.row)) }
        Components.MenuItem { text: more.kept ? "Remove from Dock" : "Keep in Dock"; onClicked: more.kept ? tasks.requestRemoveLauncher(more.launcher) : tasks.requestAddLauncher(more.launcher) }
        Components.MenuItem { separator: true; visible: more.running }
        Components.MenuItem { text: "Quit"; visible: more.running; onClicked: tasks.requestClose(tasks.makeModelIndex(more.row)) }
    }

    PlasmaCore.Dialog {
        id: lens
        location: PlasmaCore.Types.Floating
        type: PlasmaCore.Dialog.Tooltip
        flags: Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus | Qt.X11BypassWindowManagerHint   // else it is kept clear of the dock itself
        backgroundHints: PlasmaCore.Dialog.NoBackground
        hideOnWindowDeactivate: false
        readonly property int side: 90 * root.u
        x: dock.screen.x + Math.round((dock.screen.width - mainItem.width) / 2)
        y: dock.screen.y + dock.screen.height - mainItem.height
        onVisibleChanged: { x = Qt.binding(function () { return dock.screen.x + Math.round((dock.screen.width - mainItem.width) / 2); }); y = Qt.binding(function () { return dock.screen.y + dock.screen.height - mainItem.height; }); }
        mainItem: Item {
            width: dock.width + 2 * lens.side
            height: dock.high + dock.low + dock.size * .8 + 44 * root.u
            DockStrip { id: big; x: lens.side; width: dock.width; height: parent.height; k: dock.grow }
            MouseArea {
                id: area
                property int away: 0
                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.LeftButton | Qt.RightButton
                function near(x, y) { return y > height - dock.high - dock.low - (dock.over ? dock.size * .5 : 0) && x > lens.side - 40 * root.u && x < width - lens.side + 40 * root.u; }
                onPositionChanged: { if (near(mouse.x, mouse.y)) { away = 0; big.mouse = Math.max(0, Math.min(dock.implicitWidth, mouse.x - lens.side)); dock.over = true; } else dock.leave(); }
                property bool been: false
                onEntered: been = true
                onExited: dock.leave()
                onPressed: big.down = big.hit(mouse.x - lens.side)
                onReleased: big.down = -1
                onClicked: dock.use(big.hit(mouse.x - lens.side), mouse.button, mouse.x)
            }
            Timer { running: lens.visible && !area.containsMouse; interval: 400; repeat: true; onTriggered: if (++area.away > (area.been ? 1 : 12)) dock.leave() }   // a mouse at rest is not seen by the new window
        }
    }
}
