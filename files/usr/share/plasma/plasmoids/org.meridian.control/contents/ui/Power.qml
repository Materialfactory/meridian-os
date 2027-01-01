import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
QtObject {
    id: power
    property var pm: PlasmaCore.DataSource {
        engine: "powermanagement"; connectedSources: sources
        onSourceAdded: { disconnectSource(source); connectSource(source); }
    }
    readonly property var dev: pm.data["PowerDevil"] || ({})
    readonly property var bat: pm.data["Battery"] || ({})
    readonly property var pro: pm.data["Power Profiles"] || ({})
    readonly property bool bright: !!dev["Screen Brightness Available"] && most > 0
    readonly property int most: dev["Maximum Screen Brightness"] || 0
    readonly property real value: most > 0 ? (dev["Screen Brightness"] || 0) / most : 0
    readonly property bool battery: !!bat["Has Cumulative"]
    readonly property int percent: bat["Percent"] || 0
    readonly property bool plugged: !!(pm.data["AC Adapter"] || {})["Plugged in"]
    readonly property var profiles: pro["Profiles"] || []
    readonly property string profile: pro["Current Profile"] || ""
    function call(what, key, v) {
        var s = pm.serviceForSource("PowerDevil"), o = s.operationDescription(what);
        o[key] = v;
        if (what === "setBrightness") o.silent = true;
        s.startOperationCall(o);
    }
    function set(v) { call("setBrightness", "brightness", Math.max(most > 100 ? 1 : 0, Math.round(Math.max(.03, v) * most))); }   // never quite black
    function next() { call("setPowerProfile", "profile", profiles[(profiles.indexOf(profile) + 1) % profiles.length]); }
}
