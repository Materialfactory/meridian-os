// A grey surface with the light from the upper left, as in 1998
import QtQuick 2.15
Rectangle {
    id: b
    property bool sunken: false
    color: "#c0c0c0"
    Rectangle { width: parent.width; height: 1; color: b.sunken ? "#808080" : "#dfdfdf" }
    Rectangle { height: parent.height; width: 1; color: b.sunken ? "#808080" : "#dfdfdf" }
    Rectangle { x: 1; y: 1; width: parent.width - 2; height: 1; color: b.sunken ? "#000000" : "#ffffff" }
    Rectangle { x: 1; y: 1; height: parent.height - 2; width: 1; color: b.sunken ? "#000000" : "#ffffff" }
    Rectangle { anchors { bottom: parent.bottom; bottomMargin: 1 } x: 1; width: parent.width - 2; height: 1; color: b.sunken ? "#dfdfdf" : "#808080" }
    Rectangle { anchors { right: parent.right; rightMargin: 1 } y: 1; height: parent.height - 2; width: 1; color: b.sunken ? "#dfdfdf" : "#808080" }
    Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: b.sunken ? "#ffffff" : "#000000" }
    Rectangle { anchors.right: parent.right; height: parent.height; width: 1; color: b.sunken ? "#ffffff" : "#000000" }
}
