// A menu window without KDE's own frame; the menus draw theirs
import QtQuick 2.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

PlasmaCore.Dialog {
    id: popup
    property int left: 0
    property int top: 0
    property bool corner: true   // stands at left, top; else the menu places itself
    readonly property rect screen: Plasmoid.screenGeometry
    location: PlasmaCore.Types.Floating
    type: PlasmaCore.Dialog.PopupMenu
    flags: Qt.WindowStaysOnTopHint
    backgroundHints: PlasmaCore.Dialog.NoBackground
    hideOnWindowDeactivate: true
    signal opened()
    function place() { x = left; y = top; }
    onLeftChanged: if (visible) place()
    onTopChanged: if (visible) place()
    function show() {
        opened();
        place();
        visible = true;
        place();
        requestActivate();
    }
}
