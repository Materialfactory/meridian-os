// Put away windows stand as icons at the bottom of the desktop; a double click brings one back
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0
import org.kde.taskmanager 0.1 as TaskManager

Item {
    id: root
    readonly property real u: PlasmaCore.Units.gridUnit / 14
    property int chosen: -1
    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation
    Plasmoid.constraintHints: PlasmaCore.Types.CanFillArea
    Layout.fillWidth: true
    Layout.fillHeight: true
    TaskManager.TasksModel {
        id: tasks
        filterNotMinimized: true
        groupMode: TaskManager.TasksModel.GroupDisabled
        sortMode: TaskManager.TasksModel.SortLastActivated
    }
    MouseArea { anchors.fill: parent; onClicked: root.chosen = -1 }
    Row {
        anchors { fill: parent; leftMargin: 8 * root.u }
        Repeater {
            model: tasks
            Item {
                id: task
                readonly property bool on: root.chosen === index
                width: 84 * root.u
                height: root.height
                PlasmaCore.IconItem {
                    id: pic
                    anchors { top: parent.top; topMargin: 4 * root.u; horizontalCenter: parent.horizontalCenter }
                    width: 34 * root.u
                    height: width
                    usesPlasmaTheme: false
                    source: model.decoration
                }
                Rectangle { anchors { fill: words; margins: -2 * root.u } color: "#000080"; visible: task.on }
                Text {
                    id: words
                    anchors { top: pic.bottom; topMargin: 4 * root.u; horizontalCenter: parent.horizontalCenter }
                    width: Math.min(implicitWidth, parent.width - 8 * root.u)
                    text: model.AppName || model.display || ""
                    color: "#ffffff"
                    font { family: "Meridian Pixel"; pixelSize: 12 * root.u }
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.WordWrap
                    maximumLineCount: 2
                    elide: Text.ElideRight
                    renderType: Text.NativeRendering
                }
                MouseArea {
                    anchors.fill: parent
                    onClicked: root.chosen = index
                    onDoubleClicked: { root.chosen = -1; tasks.requestActivate(tasks.makeModelIndex(index)); }
                }
            }
        }
    }
}
