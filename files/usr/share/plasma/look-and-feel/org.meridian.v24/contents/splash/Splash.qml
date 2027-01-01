import QtQuick 2.15
// Continues the boot screen: plays the same scene, which Meridian Mixer keeps in /var/lib/meridian/boot (see /usr/lib/meridian/bootdraw.py).
Rectangle {
    id: root
    color: "#0b0f16"
    property int stage
    readonly property string place: "file:///var/lib/meridian/boot/"
    readonly property bool slow: GraphicsInfo.api === GraphicsInfo.Software
    readonly property real u: Math.max(0.6, height / 1080)
    readonly property real mid: height * 0.42
    property var scene: null
    property int n: 0
    function at(v) { return typeof v === "number" ? v : v[root.n] }
    Component.onCompleted: {
        try {
            var r = new XMLHttpRequest();
            r.open("GET", place + "scene.json", false);
            r.send();
            var s = JSON.parse(r.responseText);
            root.n = s.intro;
            root.scene = s;
        } catch (e) { console.warn("no boot screen to show:", e) }
    }
    gradient: Gradient {
        GradientStop { position: 0; color: root.scene ? root.scene.top : "#0b0f16" }
        GradientStop { position: 1; color: root.scene ? root.scene.bottom : "#0b0f16" }
    }
    // fewer steps without working 3D graphics (see /usr/local/bin/ksplashqml)
    Timer {
        interval: root.slow ? 80 : 40; repeat: true
        running: root.scene !== null && !root.own && root.scene.frames - root.scene.intro > 1
        onTriggered: { var s = root.scene; root.n = s.intro + Math.floor(Date.now() / 40) % (s.frames - s.intro) }
    }
    // Meridian 1.0 and 1.2 had loading screens of their own: those are shown as they were
    readonly property string own: root.scene && /^v[0-9]+$/.test(root.scene.own || "") ? root.scene.own : ""
    Loader {
        anchors.fill: parent
        source: root.own ? "file:///usr/share/meridian/boot-screens/" + root.own + "/Splash.qml" : ""
        onLoaded: item.stage = Qt.binding(function () { return root.stage })
    }
    Repeater {
        model: root.scene && !root.own ? root.scene.els.length : 0
        Item {
            id: part
            readonly property var e: root.scene.els[index]
            z: e.z
            // the pictures of the beginning are not needed any more
            readonly property bool used: typeof e.o === "number" || Math.max.apply(null, e.o.slice(root.scene.intro)) > 0
            anchors.fill: parent
            // a large glow that breathes is too much work without 3D graphics
            opacity: root.slow && e.img === "glow" ? 0.6 : root.at(e.o)
            Image {
                visible: part.e.kind === "cover"
                anchors.fill: parent
                source: visible ? root.place + part.e.img + ".png" : ""
                fillMode: Image.PreserveAspectCrop; smooth: true
            }
            Repeater {
                model: part.e.kind === "band" ? 2 : 0
                Image {
                    width: root.width + 1; height: Math.max(1, part.e.h * root.u)
                    x: Math.round((root.at(part.e.x) - index) * root.width); y: root.height - height
                    source: root.place + part.e.img + ".png"; smooth: true
                }
            }
            Image {
                visible: part.used && part.e.kind !== "cover" && part.e.kind !== "band" && part.e.kind !== "film"
                width: part.e.w * root.at(part.e.s) * root.u; height: part.e.h * root.at(part.e.s) * root.u
                x: root.width / 2 + root.at(part.e.x) * root.u - width / 2; y: root.mid + root.at(part.e.y) * root.u - height / 2
                source: visible ? root.place + part.e.img + ".png" : ""; smooth: true; mipmap: true
            }
            Item {   // one picture with many moments side by side: only the one of now is shown
                readonly property bool film: part.e.kind === "film" && part.used
                readonly property var c: film ? part.e.cells : [1, 1, 0, 1]
                readonly property int i: Math.max(0, Math.min(c[0] * c[1] - 1, Math.floor((root.n - c[2]) * c[0] * c[1] / (c[3] - c[2]))))
                visible: film
                clip: true
                width: Math.round(part.e.w * root.u); height: Math.round(part.e.h * root.u)
                x: Math.round(root.width / 2 + root.at(part.e.x) * root.u - width / 2); y: Math.round(root.mid + root.at(part.e.y) * root.u - height / 2)
                Image {
                    width: parent.width * parent.c[0]; height: parent.height * parent.c[1]
                    x: -(parent.i % parent.c[0]) * parent.width; y: -Math.floor(parent.i / parent.c[0]) * parent.height
                    source: parent.film ? root.place + part.e.img + ".png" : ""; smooth: true
                }
            }
        }
    }
}
