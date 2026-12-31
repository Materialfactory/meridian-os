import QtQuick 2.15
Rectangle {
    id: root
    color: "#0b0f16"
    property int stage
    Image { id: logo; anchors.centerIn: parent; source: "images/logo.svg"; sourceSize.width: 140; sourceSize.height: 140 }
    Rectangle {
        anchors { top: logo.bottom; topMargin: 48; horizontalCenter: parent.horizontalCenter }
        width: 180; height: 4; radius: 2; color: "#30ffffff"
        Rectangle { height: 4; radius: 2; color: "#5b9cf0"; width: parent.width * Math.min(1, root.stage / 6); Behavior on width { NumberAnimation { duration: 250 } } }
    }
}
