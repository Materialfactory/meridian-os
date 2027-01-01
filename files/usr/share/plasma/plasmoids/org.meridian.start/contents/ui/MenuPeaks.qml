// The start menu of the Default theme since 3.0: the wallpaper with a greeting on top, a search field, pinned programs, the files opened last, and the ways out
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.private.kicker 0.1 as Kicker

Popup {
    id: menu
    glass: root.glass
    readonly property real u: root.u * Math.min(1, (screen.height - root.height - 44 * root.u) / (590 * root.u), (screen.width - 20 * root.u) / (820 * root.u))   // smaller on small screens
    readonly property bool dark: root.dark
    readonly property color ink: dark ? "#f2f6ff" : "#14213d"
    readonly property color dim: dark ? (glass ? "#c6d2ec" : "#a9b9da") : glass ? "#33436a" : "#4b5c80"
    readonly property color accent: dark ? "#8fbaff" : "#2f6bf2"
    readonly property color over: dark ? "#9cbcff" : "#ffffff"
    readonly property color back: dark ? "#0f1836" : "#e4eefc"
    left: screen.x + (screen.width - box.width) / 2
    top: screen.y + screen.height - root.height - box.height - 24 * u
    onOpened: { box.all = false; search.text = ""; hour.start(); recent.refresh(); paper.find(); search.forceActiveFocus(); }
    function start(a) {
        if (a.sum !== undefined) { search.text = a.sum; return; }   // go on calculating with it
        visible = false; apps.go(a);
    }
    function sum(t) {   // "12 * 3.5", "15% of 80", "(4+5)/2"
        var s = t.trim().replace(/=$/, "");
        if (Qt.locale().decimalPoint === ".") s = s.replace(/\d{1,3}(,\d{3})+(?!\d)/g, function (n) { return n.replace(/,/g, ""); });   // 1,000
        s = s.replace(/(\d),(\d)/g, "$1.$2").replace(/×/g, "*").replace(/÷/g, "/").replace(/%\s*of\s*/gi, "/100*").replace(/%/g, "/100").replace(/\^/g, "**");
        if (!/^[\d\s.+\-*\/()]+$/.test(s) || !/\d\s*[+\-*\/]/.test(s) || /\/\/|\/\*/.test(s)) return [];   // nothing but a sum is ever calculated
        var v;
        try { v = eval(s.replace(/(^|[^\d.])0+(?=\d)/g, "$1")); } catch (e) { return []; }
        if (typeof v !== "number" || !isFinite(v)) return [];
        v = String(parseFloat(v.toPrecision(12)));
        return [{name: "= " + v, more: t.trim(), icon: "kcalc", sum: v}];
    }
    readonly property var pinned: ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "org.kde.kwrite", "org.kde.kolourpaint", "org.kde.kcalc", "org.kde.gwenview", "org.kde.okular", "org.kde.discover",
                                   "meridian-mixer", "meridian-backup", "meridian-install", "org.kde.ark", "systemsettings", "org.kde.spectacle", "org.kde.plasma-systemmonitor", "meridian-about"]
    readonly property var folders: [{name: "Home", icon: "user-home", place: "HOME"}, {name: "Documents", icon: "folder-documents", place: "DOCUMENTS"}, {name: "Downloads", icon: "folder-downloads", place: "DOWNLOAD"},
                                    {name: "Pictures", icon: "folder-pictures", place: "PICTURES"}]

    component Label: Text { color: menu.ink; font { family: "Inter"; pixelSize: 13 * menu.u } renderType: Text.NativeRendering; elide: Text.ElideRight }
    component Glow: Rectangle {   // lights up below the pointer
        property bool hot
        property bool down
        property real still: 0
        anchors.fill: parent; radius: 14 * menu.u; color: menu.over
        opacity: down ? (menu.dark ? .26 : 1) : hot ? (menu.dark ? .17 : .85) : still
    }
    component Line: Item {   // a file or a folder
        id: line
        property alias icon: small.source
        property alias name: title.text
        property alias more: below.text
        signal used()
        width: 262 * menu.u; height: 57 * menu.u
        Glow { hot: a2.containsMouse; down: a2.pressed; still: menu.dark ? .08 : .55 }
        PlasmaCore.IconItem { id: small; x: 12 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 32 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false }
        Column {
            x: 56 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: parent.width - x - 10 * menu.u; spacing: 2 * menu.u
            Label { id: title; width: parent.width; elide: Text.ElideMiddle }
            Label { id: below; width: parent.width; visible: text !== ""; color: menu.dim; font.pixelSize: 11 * menu.u; elide: Text.ElideMiddle }
        }
        MouseArea { id: a2; anchors.fill: parent; hoverEnabled: true; onClicked: line.used(); Accessible.role: Accessible.Button; Accessible.name: title.text }
    }
    component Way: Item {   // a square button with a picture
        id: way
        property alias icon: picture.source
        property string tip
        signal used()
        width: 38 * menu.u; height: width
        Glow { radius: 12 * menu.u; hot: a9.containsMouse; down: a9.pressed; still: menu.dark ? .09 : .55 }
        PlasmaCore.IconItem { id: picture; anchors.centerIn: parent; roundToIconSize: false; width: 19 * menu.u; height: width }
        Rectangle {
            visible: a9.containsMouse
            anchors { bottom: parent.top; bottomMargin: 7 * menu.u; horizontalCenter: parent.horizontalCenter }
            width: word.width + 18 * menu.u; height: 24 * menu.u; radius: 8 * menu.u
            color: menu.dark ? "#26345f" : "#ffffff"; border { width: 1; color: menu.dark ? "#40a9c6ff" : "#331b2b52" }
            Label { id: word; anchors.centerIn: parent; text: way.tip; font.pixelSize: 12 * menu.u }
        }
        MouseArea { id: a9; anchors.fill: parent; hoverEnabled: true; onClicked: way.used(); Accessible.role: Accessible.Button; Accessible.name: way.tip }
    }

    mainItem: Item {
        id: box
        property bool all: false
        property string hello
        property string day
        readonly property string find: search.text
        property var more: []   // settings and files, a moment after the programs
        Timer {
            id: later
            interval: 220
            onTriggered: { finder.connectedSources = []; if (search.text.trim()) finder.connectSource("/usr/libexec/meridian-find " + Qt.btoa(search.text.trim())); }
        }
        PlasmaCore.DataSource {
            id: finder
            engine: "executable"
            onNewData: {
                disconnectSource(sourceName);
                if (sourceName !== "/usr/libexec/meridian-find " + Qt.btoa(search.text.trim())) return;   // typed on since
                var l = [];
                try { l = JSON.parse(data.stdout); } catch (e) { }
                box.more = l.map(function (f) { return {name: f.name, more: f.more, icon: f.icon === "text-plain" ? "text-x-generic" : f.icon,
                    cmd: f.kind === "setting" ? "systemsettings " + f.path : "kioclient5 exec '" + f.path.replace(/'/g, "'\\''") + "' >/dev/null 2>&1"}; });   // what it opens lives on, and must not write to us
            }
        }
        width: 820 * menu.u
        height: 578 * menu.u
        focus: true
        PlasmaCore.DataSource {   // which wallpaper is on the desktop now; it may have been changed in the settings of KDE, too
            id: paper
            engine: "executable"
            property string file
            readonly property string usual: "/usr/share/wallpapers/Meridian" + (menu.dark ? "Summit" : "ClearDay") + "/contents/images/1280x800.jpg"
            function find() {
                connectSource("f=${XDG_CONFIG_HOME:-$HOME/.config}/plasma-org.kde.plasma.desktop-appletsrc; p=$(sed -n '/^\\[Containments\\]\\[[0-9]*\\]\\[Wallpaper\\]\\[org.kde.image\\]\\[General\\]/,/^$/s/^Image=//p' \"$f\" | tail -n 1); p=${p#file://};"
                    + " if [ -d \"$p\" ]; then for i in \"$p\"/contents/images/1280x800.* \"$p\"/contents/images/2560x1600.* \"$p\"/contents/images/*; do [ -f \"$i\" ] && break; done; p=$i; fi; [ -f \"$p\" ] && printf %s \"$p\"");
            }
            onNewData: { disconnectSource(sourceName); file = data.stdout || usual; }
        }
        Kicker.RecentUsageModel { id: recent; shownItems: Kicker.RecentUsageModel.OnlyDocs; ordering: 0 }
        Timer {
            id: hour
            interval: 1; onTriggered: {
                var n = new Date(), h = n.getHours();
                box.hello = (h < 5 ? "Good night" : h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening") + (apps.userName ? ", " + apps.userName : "");
                box.day = Qt.formatDate(n, "dddd, d MMMM");
            }
        }
        Rectangle { visible: !menu.glass; anchors.fill: parent; radius: 24 * menu.u; color: menu.back }
        // the upper part of the wallpaper, with round corners made of single rows, because masks need working 3D graphics
        Repeater {
            id: rows
            readonly property int r: Math.round(24 * menu.u)
            readonly property url file: paper.file ? "file://" + encodeURI(paper.file).replace(/#/g, "%23").replace(/\?/g, "%3F") : ""
            model: menu.glass ? 0 : r + 1
            Item {
                readonly property int inset: index < rows.r ? Math.ceil(rows.r - Math.sqrt(rows.r * rows.r - Math.pow(rows.r - index - .5, 2))) : 0
                x: inset; y: index; width: box.width - 2 * inset; height: index < rows.r ? 1 : Math.round(view.height) - index
                clip: true
                Image { x: -parent.inset; y: -Math.max(0, Math.round((height - view.height) * .22)) - index; source: rows.file; sourceSize.width: Math.round(box.width) }
            }
        }
        Canvas {   // darker below the words, and fading into the menu
            id: view
            visible: !menu.glass
            readonly property color back: menu.back
            width: parent.width; height: 176 * menu.u
            onBackChanged: requestPaint()
            onWidthChanged: requestPaint()
            onPaint: {
                var c = getContext("2d"), w = width, h = height, r = 24 * menu.u;
                c.reset();
                c.beginPath(); c.moveTo(0, h); c.lineTo(0, r); c.arcTo(0, 0, r, 0, r); c.lineTo(w - r, 0); c.arcTo(w, 0, w, r, r); c.lineTo(w, h); c.closePath(); c.clip();
                var g = c.createLinearGradient(0, 0, w * .62, 0), t = menu.dark ? "rgba(5,11,30," : "rgba(18,52,124,";
                g.addColorStop(0, t + ".62)"); g.addColorStop(1, t + "0)"); c.fillStyle = g; c.fillRect(0, 0, w, h);
                var b = back, s = "rgba(" + Math.round(b.r * 255) + "," + Math.round(b.g * 255) + "," + Math.round(b.b * 255) + ",";
                g = c.createLinearGradient(0, h * .52, 0, h); g.addColorStop(0, s + "0)"); g.addColorStop(1, s + "1)"); c.fillStyle = g; c.fillRect(0, h * .5, w, h * .5 + 1);
            }
        }
        Rectangle { visible: !menu.glass; anchors.fill: parent; radius: 24 * menu.u; color: "transparent"; border { width: 1; color: menu.dark ? "#40a9c6ff" : "#c0ffffff" } }

        // who and when
        Label { x: 30 * menu.u; y: 28 * menu.u; width: 560 * menu.u; text: box.hello; color: menu.glass ? menu.ink : "#ffffff"; font { pixelSize: 28 * menu.u; weight: Font.DemiBold } }
        Label { x: 31 * menu.u; y: 66 * menu.u; text: box.day; color: menu.glass ? menu.dim : "#e2ecff"; font.pixelSize: 14 * menu.u }

        Rectangle {   // search
            x: 30 * menu.u; y: 122 * menu.u; width: parent.width - 2 * x; height: 48 * menu.u; radius: 16 * menu.u
            color: menu.glass ? (menu.dark ? "#26ffffff" : "#90ffffff") : menu.dark ? "#f0131f42" : "#f4ffffff"
            border { width: search.text ? 2 : 1; color: search.text ? menu.accent : menu.dark ? "#48a9c6ff" : "#2c1b2b52" }
            PlasmaCore.IconItem { id: lens; x: 17 * menu.u; anchors.verticalCenter: parent.verticalCenter; roundToIconSize: false; width: 20 * menu.u; height: width; source: "search" }
            TextInput {
                id: search
                anchors { left: lens.right; leftMargin: 12 * menu.u; right: parent.right; rightMargin: 16 * menu.u; verticalCenter: parent.verticalCenter }
                font { family: "Inter"; pixelSize: 15 * menu.u }
                color: menu.ink; clip: true; focus: true; selectByMouse: true; selectionColor: menu.accent
                onTextChanged: { hits.currentIndex = 0; box.more = []; later.restart(); }
                Keys.onUpPressed: hits.decrementCurrentIndex()
                Keys.onDownPressed: hits.incrementCurrentIndex()
                Keys.onEscapePressed: text ? text = "" : menu.visible = false
                onAccepted: { var a = text ? hits.model[hits.currentIndex] : null; if (a) menu.start(a); }
                Label { visible: !search.text; anchors.verticalCenter: parent.verticalCenter; text: "Search programs, files and settings, or type a sum"; color: menu.dim; font.pixelSize: 15 * menu.u }
            }
        }

        Label {
            x: 34 * menu.u; y: 192 * menu.u; color: menu.dim; font { pixelSize: 13 * menu.u; weight: Font.DemiBold }
            text: box.find ? (hits.count ? "Found" : "Nothing found for \u201c" + box.find + "\u201d") : box.all ? "All programs" : "Pinned"
        }
        Item {
            visible: !box.find
            x: (box.all ? 790 : 506) * menu.u - width; y: 186 * menu.u; width: more.width + 20 * menu.u; height: 28 * menu.u
            Glow { radius: height / 2; hot: a0.containsMouse; down: a0.pressed }
            Label { id: more; anchors.centerIn: parent; text: box.all ? "\u2039  Back" : "All programs  \u203a"; color: menu.accent; font { pixelSize: 13 * menu.u; weight: Font.DemiBold } }
            MouseArea { id: a0; anchors.fill: parent; hoverEnabled: true; onClicked: { box.all = !box.all; every.positionViewAtBeginning(); } }
        }

        Item {   // first page
            visible: !box.all && !box.find
            anchors.fill: parent
            Grid {
                x: 26 * menu.u; y: 220 * menu.u; columns: 5
                Repeater {
                    model: apps.pick(menu.pinned).slice(0, 15)
                    Item {
                        width: 96 * menu.u; height: 90 * menu.u
                        Item {
                            anchors { fill: parent; margins: 2 * menu.u }
                            Glow { hot: a1.containsMouse; down: a1.pressed }
                            PlasmaCore.IconItem { anchors.horizontalCenter: parent.horizontalCenter; y: 7 * menu.u; width: 48 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.icon; scale: a1.pressed ? .92 : 1 }
                            Label { x: 3 * menu.u; y: 61 * menu.u; width: parent.width - 2 * x; horizontalAlignment: Text.AlignHCenter; text: modelData.name; font.pixelSize: 12 * menu.u }
                            MouseArea { id: a1; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                        }
                    }
                }
            }
            Label { x: 532 * menu.u; y: 192 * menu.u; text: recent.count ? "Last opened" : "Your files"; color: menu.dim; font { pixelSize: 13 * menu.u; weight: Font.DemiBold } }
            Column {
                x: 528 * menu.u; y: 222 * menu.u; spacing: 7 * menu.u
                Repeater {
                    model: recent
                    Line {
                        visible: index < 4
                        icon: model.decoration; name: model.display || ""; more: model.description || ""
                        onUsed: { menu.visible = false; recent.trigger(index, "", null); }
                    }
                }
                Repeater {   // and where files usually are, as long as there is room
                    model: menu.folders.slice(0, Math.max(0, 4 - recent.count))
                    Line { icon: modelData.icon; name: modelData.name; onUsed: menu.start(modelData) }
                }
            }
        }

        GridView {   // all of them
            id: every
            visible: box.all && !box.find
            x: 30 * menu.u; y: 222 * menu.u; width: parent.width - 2 * x + 10 * menu.u; height: 274 * menu.u
            clip: true; boundsBehavior: Flickable.StopAtBounds
            cellWidth: 256 * menu.u; cellHeight: 55 * menu.u
            model: box.all ? apps.all() : []
            delegate: Item {
                width: every.cellWidth; height: every.cellHeight
                Item {
                    width: 246 * menu.u; height: 47 * menu.u
                    Glow { hot: a3.containsMouse; down: a3.pressed; still: menu.dark ? .06 : .45; radius: 12 * menu.u }
                    PlasmaCore.IconItem { x: 10 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 30 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.icon }
                    Label { x: 50 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: parent.width - x - 8 * menu.u; text: modelData.name }
                    MouseArea { id: a3; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
                }
            }
        }

        ListView {   // found
            id: hits
            visible: !!box.find
            x: 30 * menu.u; y: 222 * menu.u; width: parent.width - 2 * x; height: 274 * menu.u
            clip: true; boundsBehavior: Flickable.StopAtBounds; spacing: 6 * menu.u
            model: box.find ? menu.sum(box.find).concat(apps.search(box.find).slice(0, box.more.length ? 4 : 99), box.more) : []
            delegate: Item {
                width: hits.width; height: 56 * menu.u
                Glow { hot: a4.containsMouse || parent.ListView.isCurrentItem; down: a4.pressed }
                Rectangle { visible: parent.ListView.isCurrentItem; x: 0; anchors.verticalCenter: parent.verticalCenter; width: 4 * menu.u; height: 24 * menu.u; radius: 2 * menu.u; color: menu.accent }
                PlasmaCore.IconItem { x: 16 * menu.u; anchors.verticalCenter: parent.verticalCenter; width: 34 * menu.u; height: width; usesPlasmaTheme: false; roundToIconSize: false; source: modelData.icon }
                Label { x: 64 * menu.u; y: (modelData.more ? 10 : 20) * menu.u; text: modelData.name; font { pixelSize: 14 * menu.u; weight: Font.Medium } }
                Label { x: 64 * menu.u; y: 31 * menu.u; width: parent.width - x - 14 * menu.u; text: modelData.more; color: menu.dim; font.pixelSize: 12 * menu.u }
                MouseArea { id: a4; anchors.fill: parent; hoverEnabled: true; onClicked: menu.start(modelData) }
            }
        }

        // who is signed in, and the ways out
        Rectangle { x: 1; y: 510 * menu.u; width: parent.width - 2; height: 1; color: menu.dark ? "#26a9c6ff" : "#1c1b2b52" }
        Rectangle {
            x: 30 * menu.u; y: 526 * menu.u; width: 36 * menu.u; height: width; radius: width / 2
            gradient: Gradient { GradientStop { position: 0; color: "#7fb0f7" } GradientStop { position: 1; color: "#3b6ef6" } }
            Label { anchors.centerIn: parent; text: (apps.userName || "?").charAt(0).toUpperCase(); color: "#ffffff"; font { pixelSize: 16 * menu.u; weight: Font.DemiBold } }
        }
        Label { x: 78 * menu.u; y: 535 * menu.u; width: 380 * menu.u; text: apps.userName; font { pixelSize: 14 * menu.u; weight: Font.DemiBold } }
        Row {
            anchors { right: parent.right; rightMargin: 30 * menu.u }
            y: 525 * menu.u; spacing: 10 * menu.u
            Way { icon: "configure"; tip: "Settings"; onUsed: menu.start({id: "systemsettings"}) }
            Way { icon: "system-lock-screen"; tip: "Lock"; onUsed: menu.start({act: "lock"}) }
            Way { icon: "system-log-out"; tip: "Sign out"; onUsed: menu.start({act: "out"}) }
            Way { icon: "system-reboot"; tip: "Restart"; onUsed: menu.start({act: "restart"}) }
            Way { icon: "system-shutdown"; tip: "Shut down"; onUsed: menu.start({act: "off"}) }
        }
    }
}
