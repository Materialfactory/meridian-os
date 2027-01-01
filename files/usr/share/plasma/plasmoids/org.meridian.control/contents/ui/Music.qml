import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
QtObject {
    property var src: PlasmaCore.DataSource { engine: "mpris2"; connectedSources: ["@multiplex"] }
    readonly property var d: src.data["@multiplex"] || ({})
    readonly property var meta: d.Metadata || ({})
    readonly property string title: meta["xesam:title"] || (meta["xesam:url"] ? decodeURIComponent(("" + meta["xesam:url"]).split("/").pop()) : "")
    readonly property string artist: [].concat(meta["xesam:artist"] || d.Identity || "").join(", ")
    readonly property string art: meta["mpris:artUrl"] || ""
    readonly property bool there: title !== "" && d.PlaybackStatus !== "Stopped"
    readonly property bool playing: d.PlaybackStatus === "Playing"
    function act(what) { var s = src.serviceForSource("@multiplex"); s.startOperationCall(s.operationDescription(what)); }
}
