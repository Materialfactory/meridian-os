import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
// Continues the boot screen (plymouth/themes/meridian): same places, same dots.
Rectangle {
    id: root
    color: "#0b0f16"
    property int stage
    readonly property real u: Math.max(0.6, height / 1080)
    readonly property real mid: height * 0.42
    property real t: 0
    // fewer steps on computers without working 3D graphics, where animations are off
    Timer { interval: PlasmaCore.Units.longDuration > 1 ? 16 : 66; running: true; repeat: true; onTriggered: root.t = (Date.now() % 2000) / 2000 }
    Image { width: 320 * root.u; height: width; x: (root.width - width) / 2; y: root.mid - height / 2; source: "images/logo.svg"; sourceSize.width: width; sourceSize.height: height }
    Image { width: 280 * root.u; height: 55 * root.u; x: (root.width - width) / 2; y: root.mid + 135 * root.u; source: "images/name.png"; smooth: true; mipmap: true }
    Repeater {
        model: ["#35cff5", "#3b82f6", "#8b5cf6"]
        Rectangle {
            // each dot glides through the centre on its own line, largest at the ends
            readonly property real c: Math.cos(2 * Math.PI * (root.t - index / 6))
            readonly property real a: Math.PI / 2 - index * Math.PI * 2 / 3
            width: root.u * (3 + 16 * Math.abs(c)); height: width; radius: width / 2; color: modelData; antialiasing: true
            x: root.width / 2 + 28 * root.u * c * Math.cos(a) - width / 2
            y: root.mid + 280 * root.u + 28 * root.u * c * Math.sin(a) - width / 2
        }
    }
}
