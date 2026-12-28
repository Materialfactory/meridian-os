# Meridian OS 1.3

A Linux desktop that sits between macOS and Windows. Built on Ubuntu 24.04 LTS with KDE Plasma 5.27.

## Try it

1. Write `meridian-os-1.3-amd64.iso` to a USB stick of 4 GB or more with balenaEtcher, or Rufus in "DD image" mode. This erases the stick.
2. Restart the computer and open its boot menu (often F12, F10, F9 or Esc), then pick the stick.
3. The desktop opens without a password. Nothing on the computer changes unless you open **Install Meridian OS**.

It needs a 64-bit Intel or AMD PC. Macs with Apple chips cannot start it. For a virtual machine, give it 4 GB of memory and 2 processors or more.

## Build it

On GitHub: open **Actions**, choose **Build and publish the ISO**, and press **Run workflow**. The ISO then appears under **Releases**.

On your own Ubuntu 24.04 computer:

    sudo ./build.sh

| Path | What it holds |
| --- | --- |
| `packages.txt` | every package that goes in |
| `files/` | everything copied over the base system |
| `files/usr/share/meridian/layout.js` | the three desktop layouts |
| `files/usr/bin/meridian-mixer` | the Mac to Windows slider |
| `files/etc/calamares/` | the installer's settings |
| `2b-warm.sh` | logs in once at build time, so the first login need not prepare everything |
| `gen/art.js`, `gen/theme.py` | draw the icons and wallpapers, write the colours and window frames |
| `files-iso/` | the start menu shown by the USB stick |
| `test-boot.sh bios\|uefi\|secure` | starts the image in QEMU |

Ubuntu is a trademark of Canonical. Meridian OS is not made or endorsed by Canonical, Apple or Microsoft.
