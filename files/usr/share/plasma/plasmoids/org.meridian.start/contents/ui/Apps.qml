// What is installed, and the ways to start it
import QtQuick 2.15
import org.kde.kcoreaddons 1.0 as KCoreAddons
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.private.sessions 2.0 as Sessions

Item {
    id: apps
    visible: false
    property alias user: user
    property bool wanted: false
    readonly property string userName: user.fullName || user.loginName
    property int turn: 0   // goes up when the list changes
    // the names people know from that system
    readonly property var known: {
        var w = {"org.kde.kcalc": "Calculator", "org.kde.kolourpaint": "Paint", "org.kde.kwrite": "Notepad", "org.kde.spectacle": "Snipping Tool", "org.kde.konsole": "Command Prompt", "org.kde.gwenview": "Photo Viewer",
                 "org.kde.okular": "Document Viewer", "org.kde.discover": "Get Programs", "org.kde.plasma-systemmonitor": "Task Manager", "org.kde.dolphin": "Explorer", "org.kde.falkon": "Internet", "systemsettings": "Control Panel"};
        if (root.look === "home" || root.look === "peaks") w = {"org.kde.kcalc": "Calculator", "org.kde.kolourpaint": "Paint", "org.kde.kwrite": "Notes", "org.kde.spectacle": "Screenshot", "org.kde.konsole": "Terminal", "org.kde.gwenview": "Photos",
                 "org.kde.okular": "Documents", "org.kde.discover": "App store", "org.kde.plasma-systemmonitor": "System Monitor", "org.kde.dolphin": "Files", "org.kde.falkon": "Browser", "systemsettings": "Settings", "org.kde.ark": "Archives"};
        if (root.look === "peaks") Object.assign(w, {"meridian-mixer": "Mixer", "org.kde.plasma-systemmonitor": "System", "meridian-about": "About", "meridian-install": "Install", "meridian-backup": "Backup", "meridian-recorder": "Recorder", "meridian-storage": "Storage", "meridian-restore": "Restore", "meridian-share": "Share", "meridian-sticky": "Sticky"});
        if (root.look === "98") Object.assign(w, {"org.kde.konsole": "DOS-style Prompt", "org.kde.gwenview": "Imaging", "org.kde.dolphin": "Explorer"});
        if ((root.look === "11" || root.look === "search")) Object.assign(w, {"org.kde.konsole": "Terminal", "org.kde.gwenview": "Photos", "org.kde.discover": "Store", "org.kde.dolphin": "File Explorer", "systemsettings": "Settings", "org.kde.falkon": "Browser"});
        if (root.look === "10" || root.look === "search10") Object.assign(w, {"org.kde.gwenview": "Photos", "org.kde.discover": "Store", "org.kde.dolphin": "File Explorer", "systemsettings": "Settings", "org.kde.falkon": "Browser"});
        if (["logo", "appname", "find", "dock"].indexOf(root.look) >= 0) Object.assign(w, {"org.kde.dolphin": "Finder", "org.kde.kwrite": "TextEdit", "org.kde.gwenview": "Photos", "org.kde.okular": "Preview", "org.kde.spectacle": "Screenshot",
                 "org.kde.konsole": "Terminal", "org.kde.discover": "Store", "org.kde.plasma-systemmonitor": "Activity Monitor", "org.kde.falkon": "Browser", "systemsettings": "System Settings", "org.kde.ark": "Archive Utility"});
        if ((root.look === "ubuntu" || root.look === "activities")) Object.assign(w, {"org.kde.kolourpaint": "Drawing", "org.kde.kwrite": "Text Editor", "org.kde.spectacle": "Screenshot", "org.kde.konsole": "Terminal", "org.kde.gwenview": "Image Viewer",
                 "org.kde.discover": "App Center", "org.kde.plasma-systemmonitor": "System Monitor", "org.kde.dolphin": "Files", "org.kde.falkon": "Web Browser", "systemsettings": "Settings"});
        return w;
    }
    KCoreAddons.KUser { id: user }
    Sessions.SessionManagement { id: session }
    property alias session: session

    PlasmaCore.DataSource {
        id: source
        engine: "apps"
        connectedSources: apps.wanted ? sources : []   // hundreds of files to read: not before the menu is opened
        onSourcesChanged: later.restart()
        onNewData: later.restart()
    }
    Timer { id: later; interval: 150; onTriggered: apps.turn++ }
    PlasmaCore.DataSource {
        id: shell
        engine: "executable"
        onNewData: disconnectSource(sourceName)
    }

    function info(id) {
        var d = source.data[id + ".desktop"];
        return d && d.name ? {id: id, name: known[id] || d.name, own: d.name, icon: d.iconName || "application-x-executable", generic: d.genericName || "", more: d.comment || "", words: (d.keywords || []).toString()} : null;
    }
    function pick(ids) {
        turn;
        return ids.filter(function (id) { var d = source.data[id + ".desktop"]; return id !== "meridian-media" || (d && d.display !== false); })
                  .map(info).filter(function (a) { return a; });
    }
    function group(path) {   // programs and sub-groups of one menu
        turn;
        var d = source.data[path], out = [];
        if (!d || !d.entries) return out;
        for (var i = 0; i < d.entries.length; i++) {
            var e = d.entries[i];
            if (e.slice(-1) === "/") {
                var g = source.data[e];
                if (g && g.display !== false && g.entries && g.name !== "Lost & Found" && group(e).length)
                    out.push({name: g.name, icon: g.iconName || "folder", path: e});
            } else if (e !== "---") {
                var x = source.data[e];
                if (x && x.display !== false && x.name && e !== "meridian-programs.desktop") out.push(info(e.replace(/\.desktop$/, "")));
            }
        }
        return out;
    }
    function all() {
        turn;
        var out = [], seen = {}, s = source.sources;
        for (var i = 0; i < s.length; i++) {
            if (s[i].slice(-8) !== ".desktop") continue;
            var d = source.data[s[i]];
            var n = known[s[i].slice(0, -8)] || (d && d.name);
            if (!d || !d.name || d.display === false || seen[n] || s[i] === "meridian-programs.desktop") continue;
            seen[n] = true;
            out.push(info(s[i].slice(0, -8)));
        }
        return out.sort(function (a, b) { return a.name.localeCompare(b.name); });
    }
    function search(t) {
        t = t.trim().toLowerCase();
        if (!t) return [];
        function rank(a) {
            var n = a.name.toLowerCase();
            return n.indexOf(t) === 0 ? 0 : n.indexOf(" " + t) >= 0 ? 1 : n.indexOf(t) >= 0 ? 2 : (a.own + " " + a.generic + " " + a.words + " " + a.more).toLowerCase().indexOf(t) >= 0 ? 3 : 9;
        }
        return all().map(function (a) { return [rank(a), a]; }).filter(function (a) { return a[0] < 9; })
                    .sort(function (a, b) { return a[0] - b[0]; }).map(function (a) { return a[1]; });
    }
    function launch(id) {
        var service = source.serviceForSource(id + ".desktop");
        service.startOperationCall(service.operationDescription("launch"));
    }
    function run(cmd) { shell.connectSource(cmd + "; : " + Date.now()); }
    function place(name) {   // DOCUMENTS, PICTURES, ... as in xdg-user-dir
        run(name === "HOME" ? "dolphin --new-window \"$HOME\"" : name.indexOf(":") > 0 ? "dolphin --new-window " + name : "dolphin --new-window \"$(xdg-user-dir " + name + ")\"");
    }
    function go(a) {
        if (a.id) launch(a.id);
        else if (a.place) place(a.place);
        else if (a.cmd) run(a.cmd);
        else if (a.act === "off") session.requestShutdown(a.now ? 0 : -1);   // now: asked already
        else if (a.act === "restart") session.requestReboot(a.now ? 0 : -1);
        else if (a.act === "out") session.requestLogout();
        else if (a.act === "lock") session.lock();
        else if (a.act === "sleep") session.suspend();
    }
}
