import QtQuick 2.15
import org.kde.plasma.private.volume 0.1
QtObject {
    property var sinks: SinkModel { }
    readonly property var sink: sinks.preferredSink
    readonly property bool there: !!sink && sink.name !== "auto_null"
    readonly property real value: there ? Math.min(1, sink.volume / PulseAudio.NormalVolume) : 0
    readonly property bool muted: there && sink.muted
    function set(v) { if (there) { sink.muted = v <= 0; sink.volume = Math.round(v * PulseAudio.NormalVolume); } }
    function mute() { if (there) sink.muted = !sink.muted; }
}
