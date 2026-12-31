import QtQuick 2.15
import QtQuick.Layouts 1.15

// The page that asks for the boot screen
Rectangle {
    id: page
    color: "#f1f3f6"
    property var screens: [
        { name: "Anniversary", picture: "boot-anniversary.png", line: "Fast and bright",
          points: ["Three logos slide past", "They get faster and faster", "Then the screen flashes white"], warning: "NOT RECOMMENDED FOR PHOTOSENSITIVE USERS" },
        { name: "Factory", picture: "boot-factory.png", line: "Big and bright",
          points: ["A ball of light in a machine", "It gets brighter and brighter", "Then the logo flies in"], warning: "NOT RECOMMENDED FOR PHOTOSENSITIVE USERS" },
        { name: "Classic", picture: "boot-classic.png", line: "Calm and simple",
          points: ["The logo stands still", "Three small dots move below it"], warning: "" },
        { name: "Energy", picture: "boot-energy.png", line: "Fast and bright",
          points: ["A dot races along the M", "The screen flashes white", "Then the logo glows"], warning: "NOT RECOMMENDED FOR PHOTOSENSITIVE USERS" },
        { name: "Splash", picture: "boot-splash.png", line: "Playful",
          points: ["Two dots hit each other", "They burst into drops", "The drops become the logo"], warning: "" }
    ]
    property string chosen: "Anniversary"
    property bool careful: false   // the box at the bottom: nothing that flashes can be picked then
    function flashes(name) { return name === "Anniversary" || name === "Factory" || name === "Energy"; }
    onCarefulChanged: settle()
    function settle() { if (careful && flashes(chosen)) chosen = "Classic"; config.packageChoice = chosen; }   // the box always wins
    function pick(name) { if (!(careful && flashes(name))) chosen = name; settle(); }
    function onActivate() { settle(); }
    function onLeave() { settle(); }
    Component.onCompleted: { if (config.packageChoice) chosen = config.packageChoice; settle(); }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 9
        Text { text: "Choose your boot screen"; font.pixelSize: 24; font.weight: Font.DemiBold; color: "#1b2130" }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            font.pixelSize: 13
            color: "#4a5264"
            text: "It is shown while the computer starts. You can change it later in Meridian Mixer."
        }
        GridLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            columns: 2
            rowSpacing: 9
            columnSpacing: 12
            Repeater {
                model: page.screens
                Rectangle {
                    id: card
                    property bool on: page.chosen === modelData.name
                    property bool off: page.careful && page.flashes(modelData.name)
                    enabled: !off
                    opacity: off ? 0.45 : 1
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
                    Accessible.description: modelData.warning
                    Accessible.checked: on
                    Rectangle {
                        id: badge
                        anchors { left: parent.left; top: parent.top; margins: 10 }
                        width: parent.width * 0.37; height: width * 0.625; color: "#0b0f16"
                        Image { anchors.fill: parent; source: modelData.picture; fillMode: Image.PreserveAspectCrop; smooth: true; mipmap: true }
                    }
                    Text { id: title; anchors { left: badge.right; leftMargin: 12; top: badge.top } text: modelData.name; font.pixelSize: 17; font.weight: Font.DemiBold; color: "#1b2130" }
                    Text { anchors { left: title.left; right: parent.right; rightMargin: 12; top: title.bottom } id: line; elide: Text.ElideRight; text: modelData.line; font.pixelSize: 12; color: "#4a5264" }
                    Rectangle {
                        anchors { right: parent.right; rightMargin: 12; verticalCenter: title.verticalCenter }
                        width: 18; height: 18; radius: 9
                        color: card.on ? "#2f7dff" : "transparent"
                        border { width: 1.5; color: card.on ? "#2f7dff" : "#98a1b3" }
                        Rectangle { anchors.centerIn: parent; width: 7; height: 7; radius: 3.5; color: "white"; visible: card.on }
                    }
                    Column {
                        anchors { left: title.left; right: parent.right; rightMargin: 10; top: line.bottom; topMargin: 3 }
                        spacing: modelData.warning ? 0 : 3
                        Repeater {
                            model: modelData.points
                            Text { width: parent.width; wrapMode: Text.WordWrap; text: "\u2022  " + modelData; font.pixelSize: 12; color: "#2b3344" }
                        }
                    }
                    Text { visible: modelData.warning !== ""; anchors { left: parent.left; right: parent.right; margins: 10; bottom: parent.bottom; bottomMargin: 6 } horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; text: modelData.warning; font.pixelSize: 12; font.weight: Font.Bold; color: "#b3261e" }
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { card.forceActiveFocus(); page.pick(modelData.name); } }
                }
            }
        }
        Item {
            id: box
            Layout.fillWidth: true
            Layout.preferredHeight: 26
            activeFocusOnTab: true
            Keys.onSpacePressed: page.careful = !page.careful
            Accessible.role: Accessible.CheckBox
            Accessible.name: label.text
            Accessible.checked: page.careful
            Rectangle {
                id: tick
                anchors.verticalCenter: parent.verticalCenter
                x: 2; width: 20; height: 20; radius: 5
                color: page.careful ? "#2f7dff" : "#ffffff"
                border { width: box.activeFocus ? 2 : 1.5; color: page.careful || box.activeFocus ? "#2f7dff" : "#98a1b3" }
                Text { anchors.centerIn: parent; visible: page.careful; text: "\u2713"; font.pixelSize: 15; font.weight: Font.Bold; color: "white" }
            }
            Text { id: label; anchors { left: tick.right; leftMargin: 10; verticalCenter: parent.verticalCenter } text: "I AM A PHOTOSENSITIVE USER"; font.pixelSize: 14; font.weight: Font.Bold; color: "#1b2130" }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { box.forceActiveFocus(); page.careful = !page.careful; } }
        }
    }
}
