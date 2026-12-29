// Só é usado se você marcar "layout da área de trabalho" ao aplicar o tema.
var panel = new Panel;
panel.location = "bottom";
panel.height = 2 * Math.round(gridUnit * 2.5 / 2);
panel.floating = true;

var kickoff = panel.addWidget("org.kde.plasma.kickoff");
kickoff.currentConfigGroup = ["General"];
kickoff.writeConfig("icon", "start-here-cos-retro-80");

panel.addWidget("org.kde.plasma.pager");
var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", ["preferred://filemanager", "preferred://browser",
    "applications:org.kde.konsole.desktop", "applications:systemsettings.desktop",
    "applications:org.kde.plasma-systemmonitor.desktop"]);
panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");

var all = desktopsForActivity(currentActivity());
for (var i = 0; i < all.length; i++) {
    all[i].wallpaperPlugin = "org.kde.image";
}
