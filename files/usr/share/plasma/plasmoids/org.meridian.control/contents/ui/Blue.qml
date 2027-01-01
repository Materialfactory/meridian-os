import QtQuick 2.15
import org.kde.bluezqt 1.0 as BluezQt
QtObject {
    property var m: BluezQt.Manager
    readonly property bool there: m.adapters.length > 0 || m.bluetoothBlocked
    readonly property bool on: m.bluetoothOperational
    readonly property string name: {
        var n = [];
        for (var i = 0; i < m.devices.length; i++) if (m.devices[i].connected) n.push(m.devices[i].name);
        return n.length > 1 ? n.length + " devices" : n[0] || "";
    }
    function set(v) {
        m.bluetoothBlocked = !v;
        for (var i = 0; i < m.adapters.length; i++) m.adapters[i].powered = v;
    }
}
