import QtQuick 2.15
Rectangle {
    color: "#1e2228"
    function onActivate() {}
    function onLeave() {}
    Image { anchors.fill: parent; source: "welcome.png"; fillMode: Image.PreserveAspectCrop }
    Rectangle { anchors { left: parent.left; right: parent.right; bottom: parent.bottom } height: 72; color: "#1e2228"
        Text { anchors.centerIn: parent; color: "white"; font.pixelSize: 20; text: "Copying Meridian OS to your computer" } }
}
