import QtQuick 2.15
import org.kde.notificationmanager 1.0 as N
QtObject {
    property var s: N.Settings { }
    property double now: Date.now()
    readonly property double till: { var t = s.notificationsInhibitedUntil; return t ? t.getTime() || 0 : 0; }
    readonly property bool on: till > now
    property var tick: Timer { interval: 20000; running: true; repeat: true; onTriggered: now = Date.now() }
    function set(v) {
        now = Date.now();
        if (v) {
            var d = new Date();
            d.setFullYear(d.getFullYear() + 1);
            s.notificationsInhibitedUntil = d;
        } else {
            s.notificationsInhibitedUntil = undefined;
            s.revokeApplicationInhibitions();
        }
        s.save();
    }
}
