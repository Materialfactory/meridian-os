// mix: 0 = Mac side, 1 = even blend, 2 = Windows side
// look: default, or a retro theme (7, 98, 31), each with one bar at the bottom
var old = panels();
for (var i = 0; i < old.length; i++) old[i].remove();
var u = gridUnit / 18;   // follow the user's font size and scaling

// Plasma 5 has no scripting property for floating, and a panel reads its setting only as it
// appears. So learn the next panel number from a throwaway panel and store the setting first.
function floatingPanel() {
    var probe = new Panel, n = probe.id;
    probe.remove();
    var views = ConfigFile("plasmashellrc", "PlasmaViews");
    for (var i = n; i < n + 3; i++) ConfigFile(views, "Panel " + i).writeEntry("floating", 1);
    return new Panel;
}

function start(p) {
    var k = p.addWidget("org.kde.plasma.kickoff");
    k.currentConfigGroup = ["General"];
    k.writeConfig("icon", look === "7" ? "/usr/share/meridian/themes/orb.png" : "meridian-start");
    k.writeConfig("favoritesPortedToKAstats", false);
}
// the cascading menu, with a wide button
function oldStart(p) {
    var k = p.addWidget("org.kde.plasma.kicker");
    k.currentConfigGroup = ["General"];
    k.writeConfig("useCustomButtonImage", true);
    k.writeConfig("customButtonImage", "file:///usr/share/meridian/themes/start" + look + ".png");
    k.writeConfig("favoritesPortedToKAstats", false);
    k.writeConfig("showRecentContacts", false);
}
function tasks(p, kind) {
    var t = p.addWidget(kind || "org.kde.plasma.icontasks");
    t.currentConfigGroup = ["General"];
    t.writeConfig("launchers", ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "org.kde.kate", "org.kde.kolourpaint",
        "org.kde.kcalc", "org.kde.discover", "meridian-mixer", "systemsettings"]
        .map(function (a) { return "applications:" + a + ".desktop"; }));
}
function tray(p) {
    p.addWidget("org.kde.plasma.systemtray");
    var c = p.addWidget("org.kde.plasma.digitalclock");
    c.currentConfigGroup = ["Appearance"];
    c.writeConfig("dateFormat", "custom");
    c.writeConfig("customDateFormat", "ddd d MMM");
    c.writeConfig("dateDisplayFormat", mix < 2 ? 1 : 0);
    if (look !== "default") {
        c.writeConfig("showDate", look === "7");
        c.writeConfig("autoFontAndSize", false);
        c.writeConfig("fontFamily", look === "7" ? "Open Sans" : "Liberation Sans");
        c.writeConfig("fontSize", 9);
    }
}

if (look === "98" || look === "31") {
    var old98 = new Panel;
    old98.location = "bottom";
    old98.height = Math.round(30 * u);
    oldStart(old98);
    if (look === "98") {   // the small icons next to Start
        var q = old98.addWidget("org.kde.plasma.quicklaunch");
        if (q) {
            q.currentConfigGroup = ["General"];
            q.writeConfig("launcherUrls", ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "meridian-mixer"]
                .map(function (a) { return "file:///usr/share/applications/" + a + ".desktop"; }));
        }
    }
    var list = old98.addWidget("org.kde.plasma.taskmanager");
    list.currentConfigGroup = ["General"];
    list.writeConfig("launchers", []);
    list.writeConfig("maxStripes", 1);
    list.writeConfig("groupingStrategy", 0);
    tray(old98);
} else if (mix < 2) {
    var bar = new Panel;
    bar.location = "top";
    bar.height = Math.round(30 * u);
    bar.addWidget("org.kde.plasma.appmenu");
    bar.addWidget("org.kde.plasma.panelspacer");
    tray(bar);

    var dock = floatingPanel();
    dock.location = "bottom";
    dock.height = Math.round(58 * u);
    dock.alignment = "center";
    dock.minimumLength = Math.round(200 * u);
    dock.maximumLength = Math.round(screenGeometry(dock.screen).width * 0.9);
    start(dock);
    tasks(dock);
    dock.addWidget("org.kde.plasma.trash");
} else {
    var task = new Panel;
    task.location = "bottom";
    task.height = Math.round((look === "7" ? 42 : 48) * u);
    start(task);
    tasks(task);
    tray(task);
    task.addWidget("org.kde.plasma.showdesktop");
}
