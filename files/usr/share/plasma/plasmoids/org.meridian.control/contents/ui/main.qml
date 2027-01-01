// The Control Center of 3.0: its button in the dock. The panel is Panel.qml; what it switches is in the files Net, Blue, Sound, Power, Quiet and Music,
// each loaded by itself: when one is missing on a computer, the others still work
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
    readonly property bool open: panel.item ? panel.item.visible : false
    property double closed: 0
    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    Plasmoid.constraintHints: PlasmaCore.Types.CanFillArea
    Plasmoid.toolTipMainText: "Control Center"
    Plasmoid.toolTipSubText: ""
    Plasmoid.onActivated: toggle()
    Layout.minimumWidth: 36 * u
    Layout.maximumWidth: 36 * u
    onOpenChanged: if (!open) closed = Date.now()
    function toggle() {
        panel.active = true;
        if (!panel.item) return;
        if (open) panel.item.visible = false;
        else if (Date.now() - closed > 250) panel.item.show();   // the click that closed it must not open it again
    }
    function run(cmd) { shell.connectSource(cmd + "; : " + Date.now()); }
    PlasmaCore.DataSource { id: shell; engine: "executable"; onNewData: disconnectSource(sourceName) }

    Loader { id: panel; active: false; source: "Panel.qml" }
    Rectangle { anchors.centerIn: parent; width: 34 * root.u; height: 38 * root.u; radius: 11 * root.u; color: root.dark ? "#9cbcff" : "#3c62b8"; opacity: root.open ? .26 : mouse.containsMouse ? .16 : 0 }
    Canvas {   // two switches
        anchors.centerIn: parent
        width: Math.round(20 * root.u); height: width
        readonly property color ink: root.dark ? "#ffffff" : "#1b2b52"
        onInkChanged: requestPaint()
        onPaint: {
            var c = getContext("2d"), k = width / 20;
            c.reset(); c.scale(k, k); c.strokeStyle = ink; c.fillStyle = ink; c.lineWidth = 1.6;
            [[1, 2, 14], [1, 11, 6]].forEach(function (s) {
                var x = s[0], y = s[1], r = 3.5;
                c.beginPath(); c.arc(x + r, y + r, r, Math.PI / 2, Math.PI * 1.5); c.lineTo(x + 18 - r, y); c.arc(x + 18 - r, y + r, r, -Math.PI / 2, Math.PI / 2); c.closePath(); c.stroke();
                c.beginPath(); c.arc(s[2] === 14 ? x + 18 - r : x + r, y + r, 1.9, 0, 2 * Math.PI); c.fill();
            });
        }
    }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; onPressed: root.toggle(); Accessible.role: Accessible.Button; Accessible.name: "Control Center" }
}
