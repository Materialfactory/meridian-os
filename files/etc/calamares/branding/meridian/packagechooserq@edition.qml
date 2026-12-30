import QtQuick 2.15
import QtQuick.Layouts 1.15

// The page that asks for the edition: four cards
Rectangle {
    id: page
    color: "#f1f3f6"
    property var editions: [
        { name: "Home", colour: "#2f7dff", line: "For you and your family",
          points: ["The full Meridian desktop", "Every theme and wallpaper", "Can sign in on its own"] },
        { name: "Pro", colour: "#1f3fae", line: "For work and making things",
          points: ["Code editor and system monitor in the dock", "Four desktops, with a switcher in the bar", "Live processor and memory meters", "Firewall on from the start", "Remembers the last 200 things you copied"] },
        { name: "Education", colour: "#12a5c9", line: "For school and studying",
          points: ["Everything in Home", "Reader and calculator in the dock", "Drawing in the dock"] },
        { name: "Enterprise", colour: "#26324d", line: "For company computers",
          points: ["System monitor in the dock", "Firewall on from the start", "Always asks for the password", "Locks after 3 minutes away"] }
    ]
    property string chosen: "Home"
    function pick(name) { chosen = name; config.packageChoice = name; }
    function onActivate() { pick(chosen); }
    function onLeave() { config.packageChoice = chosen; }
    Component.onCompleted: { if (config.packageChoice) chosen = config.packageChoice; pick(chosen); }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 12
        Text { text: "Choose your edition"; font.pixelSize: 24; font.weight: Font.DemiBold; color: "#1b2130" }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            font.pixelSize: 13
            color: "#4a5264"
            text: "All of them are free and have the same programs. They differ in how they are set up."
        }
        GridLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            columns: 2
            rowSpacing: 12
            columnSpacing: 12
            Repeater {
                model: page.editions
                Rectangle {
                    id: card
                    property bool on: page.chosen === modelData.name
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.preferredWidth: 1
                    Layout.preferredHeight: 1
                    radius: 12
                    color: on ? "#e6efff" : "#ffffff"
                    border.width: on || activeFocus ? 2 : 1
                    border.color: on ? "#2f7dff" : activeFocus ? "#7fa9f5" : "#d3d8e2"
                    activeFocusOnTab: true
                    Keys.onSpacePressed: page.pick(modelData.name)
                    Keys.onReturnPressed: page.pick(modelData.name)
                    Accessible.role: Accessible.RadioButton
                    Accessible.name: modelData.name
                    Accessible.checked: on
                    Rectangle {
                        id: badge
                        x: 14; y: 14; width: 38; height: 38; radius: 10
                        color: modelData.colour
                        Image { anchors.centerIn: parent; width: 26; height: 26; source: "logo.png"; fillMode: Image.PreserveAspectFit; mipmap: true }
                    }
                    Text { id: title; anchors { left: badge.right; leftMargin: 11; top: badge.top; topMargin: -1 } text: modelData.name; font.pixelSize: 17; font.weight: Font.DemiBold; color: "#1b2130" }
                    Text { anchors { left: title.left; right: parent.right; rightMargin: 40; top: title.bottom } elide: Text.ElideRight; text: modelData.line; font.pixelSize: 12; color: "#4a5264" }
                    Rectangle {
                        anchors { right: parent.right; top: parent.top; margins: 14 }
                        width: 18; height: 18; radius: 9
                        color: card.on ? "#2f7dff" : "transparent"
                        border { width: 1.5; color: card.on ? "#2f7dff" : "#98a1b3" }
                        Rectangle { anchors.centerIn: parent; width: 7; height: 7; radius: 3.5; color: "white"; visible: card.on }
                    }
                    Column {
                        anchors { left: parent.left; leftMargin: 16; right: parent.right; rightMargin: 12; top: badge.bottom; topMargin: 12 }
                        spacing: 5
                        Repeater {
                            model: modelData.points
                            Text { width: parent.width; elide: Text.ElideRight; text: "\u2022  " + modelData; font.pixelSize: 13; color: "#2b3344" }
                        }
                    }
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { card.forceActiveFocus(); page.pick(modelData.name); } }
                }
            }
        }
    }
}
