// All programs over the whole screen, on the blurred wallpaper
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

Popup {
    id: menu
    readonly property real u: root.u
    readonly property rect room: Qt.rect(0, 0, screen.width, screen.height)
    readonly property string face: "Inter"
    flags: Qt.WindowStaysOnTopHint | Qt.X11BypassWindowManagerHint   // over the bars too
    left: screen.x + room.x
    top: screen.y + room.y
    onOpened: { search.text = ""; pages.currentIndex = 0; pages.pick = 0; search.forceActiveFocus(); }
    function start(a) { visible = false; apps.go(a); }

    mainItem: Rectangle {
        id: box
        width: menu.room.width
        height: menu.room.height
        color: "#33506a"
        opacity: menu.visible ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 160 } }
        Image { anchors.fill: parent; source: "file:///usr/share/wallpapers/Meridianmac/contents/images/blurred.jpg"; fillMode: Image.PreserveAspectCrop; smooth: true }
        Rectangle { anchors.fill: parent; color: "#000000"; opacity: .22 }
        focus: true
        MouseArea { anchors.fill: parent; onClicked: menu.visible = false; onWheel: wheel.angleDelta.y < 0 ? pages.incrementCurrentIndex() : pages.decrementCurrentIndex() }
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 40 * menu.u; width: 250 * menu.u; height: 32 * menu.u; radius: 7 * menu.u
            color: "#40ffffff"
            border { width: 1; color: "#50ffffff" }
            Canvas {
                id: lens
                x: 15 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 15 * menu.u; height: width
                onPaint: { var c = getContext("2d"), k = width / 15; c.scale(k, k); c.strokeStyle = "#d8d8d8"; c.lineWidth = 2; c.beginPath(); c.arc(6, 6, 4.6, 0, 7); c.stroke(); c.beginPath(); c.moveTo(9.4, 9.4); c.lineTo(14, 14); c.stroke(); }
            }
            TextInput {
                id: search
                anchors { left: lens.right; leftMargin: 11 * menu.u; right: parent.right; rightMargin: 16 * menu.u; verticalCenter: parent.verticalCenter }
                font { family: menu.face; pixelSize: 15 * menu.u }
                color: "#ffffff"; clip: true; focus: true; selectByMouse: true
                onTextChanged: { pages.currentIndex = 0; pages.pick = 0; }
                Keys.onPressed: {
                    var d = {}; d[Qt.Key_Left] = -1; d[Qt.Key_Right] = 1; d[Qt.Key_Up] = -pages.across; d[Qt.Key_Down] = pages.across;
                    if (d[event.key] === undefined || (text && cursorPosition < text.length && Math.abs(d[event.key]) === 1)) return;
                    pages.pick = Math.max(0, Math.min(pages.list.length - 1, pages.pick + d[event.key]));
                    pages.currentIndex = Math.floor(pages.pick / pages.each);
                    pages.marked = true;
                    event.accepted = true;
                }
                Keys.onEscapePressed: text ? text = "" : menu.visible = false
                onAccepted: if (pages.list[pages.pick]) menu.start(pages.list[pages.pick])
                Text { visible: !search.text; anchors.verticalCenter: parent.verticalCenter; text: "Search"; color: "#d8dde4"; font: search.font; renderType: Text.NativeRendering }
            }
        }
        ListView {
            id: pages
            readonly property int across: Math.max(3, Math.min(7, Math.floor((box.width - 120 * menu.u) / (150 * menu.u))))
            readonly property int down: Math.max(2, Math.min(5, Math.floor(height / (150 * menu.u))))
            readonly property int each: across * down
            readonly property var list: search.text ? apps.search(search.text) : apps.all()
            property int pick: 0
            property bool marked: false
            anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: 92 * menu.u; bottom: parent.bottom; bottomMargin: 120 * menu.u }
            orientation: ListView.Horizontal; snapMode: ListView.SnapOneItem; highlightRangeMode: ListView.StrictlyEnforceRange; highlightMoveDuration: 260
            interactive: false; clip: true
            model: Math.ceil(list.length / each)
            delegate: Item {
                readonly property int page: index
                width: pages.width; height: pages.height
                Grid {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: search.text ? 10 * menu.u : Math.max(0, (parent.height - pages.down * 150 * menu.u) / 2)
                    columns: search.text ? Math.min(pages.across, Math.max(1, pages.list.length)) : pages.across
                    columnSpacing: Math.min(44 * menu.u, (box.width - 100 * menu.u) / pages.across - 140 * menu.u); rowSpacing: 16 * menu.u
                    Repeater {
                        model: pages.list.slice(parent.parent.page * pages.each, (parent.parent.page + 1) * pages.each)
                        Rectangle {
                            width: 140 * menu.u; height: 134 * menu.u; radius: 16 * menu.u
                            readonly property bool chosen: (search.text || pages.marked) && page * pages.each + index === pages.pick
                            color: chosen ? "#40ffffff" : "transparent"
                            PlasmaCore.IconItem { anchors.horizontalCenter: parent.horizontalCenter; y: 12 * menu.u; width: 88 * menu.u; height: width; usesPlasmaTheme: false; source: modelData.icon; opacity: a1.pressed ? .6 : 1 }
                            Text { x: 6 * menu.u; y: 106 * menu.u; width: parent.width - 2 * x; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; maximumLineCount: a1.containsMouse ? 2 : 1; wrapMode: Text.Wrap; text: modelData.name; color: "#fff"; font { family: menu.face; pixelSize: 14 * menu.u } renderType: Text.NativeRendering }
                            MouseArea { id: a1; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                        }
                    }
                }
            }
        }
        Text { visible: !pages.list.length; anchors.centerIn: parent; text: "No results."; color: "#d0d0d0"; font { family: menu.face; pixelSize: 24 * menu.u } }
        Row {
            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 96 * menu.u }
            spacing: 14 * menu.u
            visible: pages.count > 1
            Repeater { model: pages.count; Rectangle { width: 10 * menu.u; height: width; radius: width / 2; color: "#fff"; opacity: index === pages.currentIndex ? 1 : .35; MouseArea { anchors { fill: parent; margins: -6 } onClicked: pages.currentIndex = index } } }
        }
        Loader {
            id: strip
            sourceComponent: own.item ? own.item.copy : null
            width: own.width; height: own.height
            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom }
            MouseArea { anchors.fill: parent; onClicked: { var i = strip.item.hit(mouse.x); menu.visible = false; if (i !== 1) own.item.use(i, Qt.LeftButton, mouse.x); } }
        }
    }
}
