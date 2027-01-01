import QtQuick 2.15
import org.kde.plasma.networkmanagement 0.2 as PlasmaNM
QtObject {
    readonly property bool there: devices.wirelessDeviceAvailable
    readonly property bool can: there && enabledOnes.wirelessHwEnabled && !PlasmaNM.Configuration.airplaneModeEnabled
    readonly property bool on: can && enabledOnes.wirelessEnabled
    readonly property bool wired: devices.wiredDeviceAvailable && !there
    readonly property string name: {   // "Home: Connected" and the like, the first line only
        var s = (status.activeConnections || "").split("\n")[0];
        return s.replace(/^[^:]*: /, "").replace(/^Connected to /, "");
    }
    readonly property string icon: pic.connectionIcon || ""
    property var devices: PlasmaNM.AvailableDevices { }
    property var enabledOnes: PlasmaNM.EnabledConnections { }
    property var status: PlasmaNM.NetworkStatus { }
    property var pic: PlasmaNM.ConnectionIcon { }
    property var hand: PlasmaNM.Handler { }
    function set(v) { hand.enableWireless(v); }
}
