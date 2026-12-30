import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0
import org.kde.ksysguard.sensors 1.0 as Sensors

// How busy the processor and the memory are: two plain bars, drawn without shaders so that they also show in a virtual machine
Item {
    id: root
    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    readonly property real u: PlasmaCore.Units.gridUnit / 18
    Layout.minimumWidth: Math.round(104 * u)
    Layout.preferredWidth: Layout.minimumWidth
    Layout.maximumWidth: Layout.minimumWidth
    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: ram; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    Column {
        anchors.centerIn: parent
        spacing: Math.round(3 * root.u)
        Repeater {
            model: [ { name: "CPU", sensor: cpu, colour: "#35a5ff" }, { name: "RAM", sensor: ram, colour: "#22c7e8" } ]
            Row {
                id: line
                readonly property real part: Math.max(0, Math.min(100, Number(modelData.sensor.value) || 0))
                spacing: Math.round(5 * root.u)
                Text { width: Math.round(24 * root.u); text: modelData.name; color: PlasmaCore.Theme.textColor; font.family: PlasmaCore.Theme.defaultFont.family; font.pixelSize: Math.round(10 * root.u) }
                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: Math.round(36 * root.u); height: Math.round(6 * root.u); radius: height / 2
                    color: Qt.rgba(PlasmaCore.Theme.textColor.r, PlasmaCore.Theme.textColor.g, PlasmaCore.Theme.textColor.b, .18)
                    Rectangle { width: Math.max(parent.height, parent.width * line.part / 100); height: parent.height; radius: parent.radius; color: modelData.colour }
                }
                Text { width: Math.round(28 * root.u); horizontalAlignment: Text.AlignRight; text: Math.round(line.part) + "%"; color: PlasmaCore.Theme.textColor; font.family: PlasmaCore.Theme.defaultFont.family; font.pixelSize: Math.round(10 * root.u) }
            }
        }
    }
    MouseArea { anchors.fill: parent; onClicked: exec.connectSource("plasma-systemmonitor"); cursorShape: Qt.PointingHandCursor }
    PlasmaCore.DataSource { id: exec; engine: "executable"; onNewData: disconnectSource(sourceName) }
}
