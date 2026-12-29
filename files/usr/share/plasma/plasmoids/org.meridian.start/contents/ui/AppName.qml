// The name of the program in front, in bold
import QtQuick 2.15
import org.kde.taskmanager 0.1 as TaskManager

Item {
    implicitWidth: words.implicitWidth + 16 * root.u
    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        onActiveTaskChanged: words.set()
        onDataChanged: words.set()
    }
    Text {
        id: words
        property string id: "org.kde.dolphin"
        property string own: ""
        function set() {
            var there = tasks.activeTask.valid;
            id = there ? String(tasks.data(tasks.activeTask, TaskManager.AbstractTasksModel.AppId) || "").replace(/\.desktop$/, "") : "org.kde.dolphin";
            own = there ? tasks.data(tasks.activeTask, TaskManager.AbstractTasksModel.AppName) || "" : "";
        }
        text: apps.known[id] || own || "Finder"
        Component.onCompleted: set()
        anchors.centerIn: parent
        color: "#1c1c1e"
        font { family: "Inter"; pixelSize: 14 * root.u; weight: Font.Bold }
        renderType: Text.NativeRendering
    }
}
