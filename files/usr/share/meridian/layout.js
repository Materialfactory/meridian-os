// mix: 0 = Mac side, 1 = even blend, 2 = Windows side
// look: default, or a theme of its own (mac, 11, 10, 7, 98, 31, ubuntu, v1: Meridian 1.0 to 1.4, v2: 2.0 to 2.4)
// logo: "peaks" puts the mountains on the start button of the Default theme
var u = gridUnit / 18;   // follow the user's font size and scaling
var old = panels();
for (var i = 0; i < old.length; i++) old[i].remove();
// a clock this file put on the desktop goes away again; one the user added stays
desktops().forEach(function (d) {
    d.widgets("org.kde.plasma.analogclock").forEach(function (w) {
        w.currentConfigGroup = ["General"];
        if (String(w.readConfig("meridian", "")) === "1") w.remove();
    });
});
// icons in columns from the upper left, as on Windows; or in rows
desktops().forEach(function (d) {
    d.currentConfigGroup = ["General"];
    d.writeConfig("alignment", look === "mac" ? 1 : 0);   // on the right there
    d.writeConfig("arrangement", ["mac", "11", "10", "7", "98"].indexOf(look) >= 0 ? 1 : 0);
    d.writeConfig("sortMode", 0);
    d.writeConfig("positions", "");
    d.reloadConfig();
});
function deskClock() {
    var d = desktops()[0];
    if (!d) return;
    var g = screenGeometry(d.screen), n = Math.round(140 * u);
    var w = d.addWidget("org.kde.plasma.analogclock", g.width - n - Math.round(24 * u), Math.round(20 * u), n, n);
    w.currentConfigGroup = ["General"];
    w.writeConfig("meridian", "1");
}

// Plasma 5 has no scripting property for floating, and a panel reads its setting only as it
// appears. So learn the next panel number from a throwaway panel and store the setting first.
function floatingPanel() {
    var probe = new Panel, n = probe.id;
    probe.remove();
    var views = ConfigFile("plasmashellrc", "PlasmaViews");
    for (var i = n; i < n + 3; i++) ConfigFile(views, "Panel " + i).writeEntry("floating", 1);
    return new Panel;
}

// the start menu that goes with the theme
function ownStart(p, as) {
    var k = p.addWidget("org.meridian.start");
    k.currentConfigGroup = ["General"];
    k.writeConfig("look", as || look);
    if (typeof logo !== "undefined" && logo === "peaks") k.writeConfig("mark", "peaks");
}
function urls(names) {
    return names.map(function (a) { return "applications:" + a + ".desktop"; });
}
// the edition chosen in the installer (meridian-edition) pins its own programs
var pins = String(ConfigFile("meridianrc", "Edition").readEntry("pins") || "").split(" ").filter(function (a) { return a; });
var pro = String(ConfigFile("meridianrc", "Edition").readEntry("name")) === "Pro";
function tasks(p, names) {
    var t = p.addWidget("org.kde.plasma.icontasks");
    t.currentConfigGroup = ["General"];
    names = names || ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "org.kde.kwrite", "org.kde.kolourpaint",
        "org.kde.kcalc", "org.kde.discover", "meridian-mixer", "systemsettings"];
    if (pro) names = names.filter(function (a) { return a !== "org.kde.kwrite"; });   // Kate takes its place
    var more = pins.filter(function (a) { return names.indexOf(a) < 0; });
    t.writeConfig("launchers", urls(names.slice(0, 2).concat(more, names.slice(2))));
    return t;
}
function clock(p, format, family, size, date) {   // date: 0 beside or below as it fits, 1 beside, 2 below
    var c = p.addWidget("org.kde.plasma.digitalclock");
    c.currentConfigGroup = ["Appearance"];
    c.writeConfig("dateFormat", "custom");
    c.writeConfig("customDateFormat", format || "ddd d MMM");
    c.writeConfig("showDate", format !== "");
    c.writeConfig("dateDisplayFormat", date);
    if (family) {
        c.writeConfig("autoFontAndSize", false);
        c.writeConfig("fontFamily", family);
        c.writeConfig("fontSize", size);
        c.writeConfig("fontWeight", 50);
    }
}
function bar(place, high) {
    var p = new Panel;
    p.location = place;
    p.height = Math.round(high * u);
    return p;
}

if (look === "98") {
    var b98 = bar("bottom", 28);
    ownStart(b98);
    var q = extras && b98.addWidget("org.kde.plasma.quicklaunch");   // the small icons next to Start
    if (q) {
        q.currentConfigGroup = ["General"];
        q.writeConfig("launcherUrls", ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "meridian-mixer"]
            .map(function (a) { return "file:///usr/share/applications/" + a + ".desktop"; }));
    }
    var list = b98.addWidget("org.kde.plasma.taskmanager");
    list.currentConfigGroup = ["General"];
    list.writeConfig("launchers", []);
    list.writeConfig("maxStripes", 1);
    list.writeConfig("groupingStrategy", 0);
    b98.addWidget("org.kde.plasma.systemtray");
    clock(b98, "", "Meridian Pixel", 9, 1);
} else if (look === "31") {   // no bar: icons of put away windows stand at the bottom of the desktop
    var low = bar("bottom", 76);
    low.hiding = "windowscover";
    low.addWidget("org.meridian.icons");
    low.addWidget("org.kde.plasma.systemtray");
    if (extras) deskClock();
} else if (look === "7") {
    var seven = bar("bottom", 40);
    ownStart(seven);
    tasks(seven, ["org.kde.falkon", "org.kde.dolphin", "meridian-mixer", "org.kde.discover"]);
    seven.addWidget("org.kde.plasma.systemtray");
    clock(seven, "M/d/yyyy", "Meridian UI", 9, 2);
    seven.addWidget("org.meridian.edge");
    if (extras) deskClock();
} else if (look === "mac") {
    var menus = bar("top", 28);
    ownStart(menus, "logo");
    ownStart(menus, "appname");
    menus.addWidget("org.kde.plasma.appmenu");
    menus.addWidget("org.kde.plasma.panelspacer");
    menus.addWidget("org.kde.plasma.systemtray");
    ownStart(menus, "find");
    clock(menus, "ddd MMM d", "Inter", 10, 1);
    var row = bar("bottom", 78);
    row.alignment = "center";
    row.minimumLength = Math.round(300 * u);
    row.maximumLength = Math.round(screenGeometry(row.screen).width * 0.96);
    ownStart(row, "dock");
} else if (look === "10") {
    var ten = bar("bottom", 40);
    ownStart(ten);
    if (extras) ownStart(ten, "search10");
    tasks(ten, ["org.kde.dolphin", "org.kde.falkon", "org.kde.discover", "meridian-mixer"]);
    ten.addWidget("org.kde.plasma.systemtray");
    clock(ten, "M/d/yyyy", "Meridian UI", 9, 2);
    ten.addWidget("org.meridian.edge");
} else if (look === "11") {
    var eleven = bar("bottom", 48);
    eleven.addWidget("org.kde.plasma.panelspacer");
    ownStart(eleven);
    if (extras) ownStart(eleven, "search");
    tasks(eleven, ["org.kde.dolphin", "org.kde.falkon", "org.kde.discover", "org.kde.konsole", "meridian-mixer"]);
    eleven.addWidget("org.kde.plasma.panelspacer");
    eleven.addWidget("org.kde.plasma.systemtray");
    clock(eleven, "M/d/yyyy", "Meridian UI", 9, 2);
    eleven.addWidget("org.meridian.edge");
} else if (look === "ubuntu") {
    var top = bar("top", 28);
    ownStart(top, "activities");
    top.addWidget("org.kde.plasma.panelspacer");
    clock(top, "MMM d", "Ubuntu", 10, 1);
    top.addWidget("org.kde.plasma.panelspacer");
    top.addWidget("org.kde.plasma.systemtray");
    var side = bar("left", 66);   // stands below the top bar
    var tall = screenGeometry(side.screen).height - top.height;
    side.alignment = "right";
    side.minimumLength = tall;
    side.maximumLength = tall;
    tasks(side, ["org.kde.falkon", "org.kde.dolphin", "org.kde.kwrite", "org.kde.discover", "meridian-mixer", "systemsettings", "org.kde.konsole"]).writeConfig("fill", true);
    side.addWidget("org.kde.plasma.trash");
    ownStart(side);
} else if (look === "v1") {   // Meridian 1.0 to 1.4: a menu bar on top and a dock
    var head = bar("top", 30);
    head.addWidget("org.kde.plasma.appmenu");
    head.addWidget("org.kde.plasma.panelspacer");
    head.addWidget("org.kde.plasma.systemtray");
    clock(head, "ddd d MMM", "", 0, 1);
    var first = floatingPanel();
    first.location = "bottom";
    first.height = Math.round(58 * u);
    first.alignment = "center";
    first.minimumLength = Math.round(200 * u);
    first.maximumLength = Math.round(screenGeometry(first.screen).width * 0.9);
    var k = first.addWidget("org.kde.plasma.kickoff");
    k.currentConfigGroup = ["General"];
    k.writeConfig("icon", "meridian-start");
    k.writeConfig("favoritesPortedToKAstats", false);
    pins = [];
    pro = false;
    tasks(first, ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "org.kde.kate", "org.kde.kolourpaint",
        "org.kde.kcalc", "org.kde.discover", "meridian-mixer", "systemsettings"]);
    first.addWidget("org.kde.plasma.trash");
} else if (look === "default") {   // one dock for everything: start, programs, what is going on, the time
    var wide = screenGeometry(0).width, one = floatingPanel();
    one.location = "bottom";
    one.height = Math.round(Math.max(52 * u, Math.min(72 * u, screenGeometry(0).height * 0.076)));
    one.alignment = "center";
    one.minimumLength = Math.round(300 * u);
    one.maximumLength = Math.round(wide - 24 * u);
    ownStart(one, "peaks");
    one.addWidget("org.meridian.line");
    var some = ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "org.kde.kwrite", "org.kde.kolourpaint", "org.kde.kcalc", "org.kde.discover", "meridian-mixer", "systemsettings"];
    if (wide < 1240 * u || pro) some = some.filter(function (a) { return a !== "org.kde.kolourpaint" && a !== "org.kde.kcalc"; });
    tasks(one, some);
    one.addWidget("org.meridian.line");
    if (pro && wide >= 1240 * u) {   // the four desktops, and how busy the computer is
        one.addWidget("org.kde.plasma.pager");
        one.addWidget("org.meridian.meters");
    }
    one.addWidget("org.kde.plasma.systemtray");
    one.addWidget("org.meridian.control");
    one.addWidget("org.meridian.today");
} else if (screenGeometry(0).width >= 1240) {   // two islands: programs in the middle, what is going on at the right
    var dock = floatingPanel();
    dock.location = "bottom";
    dock.height = Math.round(56 * u);
    dock.alignment = "center";
    dock.minimumLength = Math.round(200 * u);
    dock.maximumLength = Math.round(screenGeometry(dock.screen).width - 2 * (pro ? 395 : 300) * u);
    ownStart(dock, "home");
    tasks(dock, ["org.kde.dolphin", "org.kde.falkon", "org.kde.konsole", "org.kde.kwrite", "org.kde.discover", "meridian-mixer", "systemsettings"]);
    var side = floatingPanel();
    side.location = "bottom";
    side.height = dock.height;
    side.alignment = "right";
    side.minimumLength = Math.round(120 * u);
    side.maximumLength = Math.round((pro ? 480 : 290) * u);
    if (pro) {   // the four desktops, and how busy the computer is
        side.addWidget("org.kde.plasma.pager");
        side.addWidget("org.meridian.meters");
    }
    side.addWidget("org.kde.plasma.systemtray");
    clock(side, "ddd d MMM", "Inter", 10, 2);
} else {
    var task = new Panel;
    task.location = "bottom";
    task.height = Math.round(48 * u);
    ownStart(task, "home");
    tasks(task);
    task.addWidget("org.kde.plasma.systemtray");
    clock(task, "ddd d MMM", "", 0, 0);
    task.addWidget("org.kde.plasma.showdesktop");
}
