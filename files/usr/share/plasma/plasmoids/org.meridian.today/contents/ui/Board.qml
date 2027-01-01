// Today: the time, the month, the to-do list and the focus timer
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore

Popup {
    id: menu
    glass: root.glass
    readonly property real u: root.u * Math.min(1, (screen.height - root.height - 40 * root.u) / (610 * root.u))
    readonly property bool dark: root.dark
    readonly property color ink: dark ? "#f2f6ff" : "#14213d"
    readonly property color dim: dark ? (glass ? "#c6d2ec" : "#a9b9da") : glass ? "#33436a" : "#4b5c80"
    readonly property color accent: dark ? "#4d8dff" : "#2f6bf2"
    readonly property color card: dark ? "#16ffffff" : "#b8ffffff"
    property point at: Qt.point(0, 0)
    left: Math.max(screen.x + 12 * u, Math.min(screen.x + screen.width - box.width - 12 * u, at.x + root.width / 2 - box.width / 2))
    top: screen.y + screen.height - root.height - box.height - 24 * u
    onOpened: { at = root.mapToGlobal(0, 0); root.now = new Date(); month.at = new Date(root.now.getFullYear(), root.now.getMonth(), 1); entry.forceActiveFocus(); }

    component Label: Text { color: menu.ink; font { family: "Inter"; pixelSize: 13 * menu.u } renderType: Text.NativeRendering; elide: Text.ElideRight }
    component Press: Rectangle {
        id: press
        property string text
        property bool strong
        property string tip: text
        signal used()
        height: 32 * menu.u; width: t.implicitWidth + 24 * menu.u; radius: 11 * menu.u
        color: strong ? menu.accent : pm.containsMouse ? (menu.dark ? "#30a9c6ff" : "#ffffff") : menu.dark ? "#14ffffff" : "#90ffffff"
        Label { id: t; anchors.centerIn: parent; text: press.text; color: press.strong ? "#ffffff" : menu.ink; font.weight: Font.Medium }
        MouseArea { id: pm; anchors.fill: parent; hoverEnabled: true; onClicked: press.used(); Accessible.role: Accessible.Button; Accessible.name: press.tip }
    }

    mainItem: Item {
        id: box
        width: 360 * menu.u; height: all.height + 40 * menu.u
        Rectangle { visible: !menu.glass; anchors.fill: parent; radius: 26 * menu.u; color: menu.dark ? "#0f1836" : "#e4eefc"; border { width: 1; color: menu.dark ? "#4a7fa8ff" : "#ffffff" } }
        Column {
            id: all
            x: 20 * menu.u; y: 18 * menu.u; width: 320 * menu.u; spacing: 12 * menu.u
            Column {
                Label { text: Qt.formatTime(root.now, Qt.locale().timeFormat(Locale.ShortFormat)); font { pixelSize: 34 * menu.u; weight: Font.DemiBold } }
                Label { text: Qt.formatDate(root.now, "dddd, d MMMM yyyy"); color: menu.dim; font.pixelSize: 14 * menu.u }
            }
            Rectangle {   // the month
                id: month
                property date at: new Date()
                readonly property int first: Qt.locale().firstDayOfWeek % 7   // 0 is Sunday
                readonly property int lead: (at.getDay() - first + 7) % 7
                readonly property int days: new Date(at.getFullYear(), at.getMonth() + 1, 0).getDate()
                width: parent.width; height: 44 * menu.u + 26 * menu.u * (1 + Math.ceil((lead + days) / 7)) + 8 * menu.u; radius: 18 * menu.u; color: menu.card
                function go(n) { at = new Date(at.getFullYear(), at.getMonth() + n, 1); }
                Label { x: 16 * menu.u; y: 14 * menu.u; text: Qt.formatDate(month.at, "MMMM yyyy"); font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
                Row {
                    anchors { right: parent.right; rightMargin: 10 * menu.u } y: 7 * menu.u; spacing: 4 * menu.u
                    Press { text: "‹"; tip: "Month before"; onUsed: month.go(-1) }
                    Press { text: "›"; tip: "Next month"; onUsed: month.go(1) }
                }
                Grid {
                    x: 12 * menu.u; y: 44 * menu.u; columns: 7
                    Repeater { model: 7; Label { width: 296 * menu.u / 7; height: 26 * menu.u; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; text: Qt.locale().dayName((index + month.first) % 7, Locale.ShortFormat).slice(0, 2); color: menu.dim; font.pixelSize: 11 * menu.u } }
                    Repeater {
                        model: month.lead + month.days
                        Item {
                            readonly property int day: index - month.lead + 1
                            readonly property bool today: day === root.now.getDate() && month.at.getMonth() === root.now.getMonth() && month.at.getFullYear() === root.now.getFullYear()
                            width: 296 * menu.u / 7; height: 26 * menu.u
                            Rectangle { visible: parent.today; anchors.centerIn: parent; width: 25 * menu.u; height: width; radius: width / 2; color: menu.accent }
                            Label { visible: parent.day > 0; anchors.centerIn: parent; text: parent.day; color: parent.today ? "#ffffff" : menu.ink; font { pixelSize: 12 * menu.u; weight: parent.today ? Font.DemiBold : Font.Normal } }
                        }
                    }
                }
                MouseArea { anchors.fill: parent; acceptedButtons: Qt.NoButton; onWheel: month.go(wheel.angleDelta.y > 0 ? -1 : 1) }
            }
            Rectangle {   // what there is to do
                width: parent.width; height: 92 * menu.u + list.height; radius: 18 * menu.u; color: menu.card
                Label { x: 16 * menu.u; y: 13 * menu.u; text: "To do"; font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
                Label {
                    readonly property int open: root.todo.filter(function (e) { return !e.d; }).length
                    anchors { right: parent.right; rightMargin: 16 * menu.u } y: 14 * menu.u; color: menu.dim; font.pixelSize: 12 * menu.u
                    text: !root.todo.length ? "" : open ? open + " left" : "All done"
                }
                ListView {
                    id: list
                    x: 10 * menu.u; y: 38 * menu.u; width: parent.width - 20 * menu.u; height: Math.min(4, count) * 32 * menu.u
                    clip: true; boundsBehavior: Flickable.StopAtBounds; model: root.todo
                    delegate: Item {
                        id: line
                        readonly property int n: index
                        width: list.width; height: 32 * menu.u
                        Rectangle { anchors.fill: parent; radius: 10 * menu.u; color: menu.accent; opacity: lm.containsMouse || gone.containsMouse ? .14 : 0 }
                        Rectangle {
                            x: 7 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 18 * menu.u; height: width; radius: width / 2
                            color: modelData.d ? menu.accent : "transparent"; border { width: 1.5; color: modelData.d ? menu.accent : menu.dim }
                            Label { visible: modelData.d; anchors.centerIn: parent; text: "✓"; color: "#ffffff"; font { pixelSize: 11 * menu.u; weight: Font.Bold } }
                        }
                        Label { x: 34 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 66 * menu.u; text: modelData.t; textFormat: Text.PlainText; color: modelData.d ? menu.dim : menu.ink; font.strikeout: modelData.d }
                        MouseArea { id: lm; anchors.fill: parent; hoverEnabled: true; onClicked: { root.todo[line.n].d = !root.todo[line.n].d; root.keep(); } Accessible.role: Accessible.CheckBox; Accessible.name: modelData.t }
                        Label { visible: lm.containsMouse || gone.containsMouse; anchors { right: parent.right; rightMargin: 10 * menu.u; verticalCenter: parent.verticalCenter } text: "×"; font.pixelSize: 17 * menu.u; color: menu.dim
                            MouseArea { id: gone; anchors { fill: parent; margins: -6 * menu.u } hoverEnabled: true; onClicked: { root.todo.splice(line.n, 1); root.keep(); } Accessible.role: Accessible.Button; Accessible.name: "Remove" } }
                    }
                }
                Rectangle {
                    x: 12 * menu.u; y: 46 * menu.u + list.height; width: parent.width - 2 * x; height: 34 * menu.u; radius: 12 * menu.u; color: menu.dark ? "#131f42" : "#ffffff"; border { width: 1; color: entry.text ? menu.accent : menu.dark ? "#38a9c6ff" : "#241b2b52" }
                    TextInput {
                        id: entry
                        anchors { left: parent.left; right: parent.right; margins: 12 * menu.u; verticalCenter: parent.verticalCenter }
                        focus: true; clip: true; selectByMouse: true; maximumLength: 200; color: menu.ink; selectionColor: menu.accent; font { family: "Inter"; pixelSize: 13 * menu.u }
                        onAccepted: { var t = text.trim(); if (t && root.read) { root.todo.push({t: t, d: false}); root.keep(); text = ""; list.positionViewAtEnd(); } }
                        Keys.onEscapePressed: menu.visible = false
                        Label { visible: !entry.text; text: "Add something and press Enter"; color: menu.dim }
                    }
                }
            }
            Rectangle {   // the focus timer
                width: parent.width; height: 62 * menu.u; radius: 18 * menu.u; color: menu.card; clip: true
                Rectangle { visible: root.going; anchors { left: parent.left; bottom: parent.bottom; leftMargin: 16 * menu.u; bottomMargin: 5 * menu.u } height: 3 * menu.u; radius: height / 2; color: menu.accent; width: (parent.width - 32 * menu.u) * (1 - root.rest / (root.length * 60000)) }
                Column {
                    x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter
                    Label { text: "Focus"; color: menu.dim; font.pixelSize: 11 * menu.u }
                    Label { text: root.clock(root.rest); font { pixelSize: 20 * menu.u; weight: Font.DemiBold } }
                }
                Row {
                    anchors { right: parent.right; rightMargin: 12 * menu.u; verticalCenter: parent.verticalCenter } spacing: 6 * menu.u
                    Press { visible: !root.going && !root.stood; text: "−"; tip: "Shorter"; onUsed: root.length = Math.max(5, root.length - 5) }
                    Press { visible: !root.going && !root.stood; text: "+"; tip: "Longer"; onUsed: root.length = Math.min(120, root.length + 5) }
                    Press { visible: root.going || root.stood > 0; text: "Stop"; onUsed: root.reset() }
                    Press { strong: true; text: root.going ? "Pause" : "Start"; onUsed: root.going ? root.pause() : root.focusOn() }
                }
            }
        }
    }
}
