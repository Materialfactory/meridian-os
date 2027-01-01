# Meridian OS 3.2

A Linux desktop that sits between macOS and Windows. Built on Ubuntu 24.04 LTS with KDE Plasma 5.27.

## Try it

1. Write `meridian-os-3.2-amd64.iso` to a USB stick of 4 GB or more with balenaEtcher, or Rufus in "DD image" mode. This erases the stick.
2. Restart the computer and open its boot menu (often F12, F10, F9 or Esc), then pick the stick.
3. The desktop opens without a password. Nothing on the computer changes unless you open **Install Meridian OS**. When it restarts at the end, take the stick out.

It needs a 64-bit Intel or AMD PC. Macs with Apple chips cannot start it. For a virtual machine, give it 4 GB of memory and 2 processors or more.

## Themes

Meridian Mixer switches between Default, macOS, Windows 11, Windows 10, Ubuntu 24.04, Windows 7, Windows 98 and Windows 3.1 style, each with a matching boot screen. It also brings back earlier versions of Meridian (1.0, 1.2, 1.4, 2.0, 2.1 and 2.4), each with its own desktop and boot screen. A box there adds the extras of the Windows styles, such as the Media Center in the 7 style. Its Boot screen page edits the boot screen, and its Appearance page puts the mountains or the M with a dot on the start button.

The two switches next to the clock open the Control Center: Wi-Fi, Bluetooth, do not disturb, night light, dark mode, power or screenshots, sound, brightness and what is playing. Windows key + Z opens the window layouts, which put windows side by side in halves, thirds or quarters, in every theme. The clock opens Today: the calendar, a to-do list and a focus timer. The start menu also finds files and settings, and works out sums. Meridian Backup copies the files of the home folder to another drive, every day if wanted, keeps older versions for 90 days and brings files back without ever replacing one. Windows key + V shows the texts copied last, with pins. Windows key + Shift + R records the screen or a part of it, with sound. Meridian Storage shows what fills the drive and cleans up. At the first sign-in, Welcome helps to choose the look.

Easy Access makes the text and the pointer bigger, magnifies the screen, turns the colours around, stops the animations and helps with the keyboard. Restore Points brings back how the desktop looked; a point is made by itself before every new theme. Screen Time shows how long each program was used, with limits and break reminders. It is off until it is turned on, and its numbers stay on the computer.

Meridian Share sends files to a phone in the same Wi-Fi and gets photos from it; the phone only scans a code. It runs while its window is open, and the address is new every time. Sticky Notes puts notes on the desktop that come back at the next sign-in. Check-up looks at the drive, memory, internet, sound, battery, version and backups and says in plain words what needs help.

Sierra is an assistant that runs on the computer itself, without an account or a key. It is one program in the start menu and does nothing until it is opened; then it downloads the model you choose (532 MB to 5.7 GB; the smallest is called River; the open model Qwen3.5) from Docker Hub. It can be removed under Options.

Sierra Code is a second program for building things with the same model. You say what you want in plain words; it makes small apps and games, tries them out itself, repairs mistakes and shows them running (closed in, without internet or your files), never code. It also makes operating systems of two kinds: a tiny one from nothing, and a real one on Linux with its own name, look, dock and apps, as an ISO that can be started and installed. Both are tried in a virtual machine you do not see, and pictures of the screen come into the chat. Everything is kept in the folder Sierra Apps.

Programs for Ubuntu can be installed with `sudo apt install`, and appear in the start menu right away. Snaps, Flatpaks (after `sudo apt install flatpak`), Steam (`sudo apt install steam-installer`) and AppImages work too.

The Default theme has one floating dock, a start menu with your last opened files, and the wallpapers Summit, First Light, Northern Lights and Clear Day. Who updates from 2.x is asked once whether to use it or to keep the desktop of 2.4.

When it opens, Meridian Mixer also looks on GitHub for a newer release of Meridian OS. Its Update page downloads that version and installs it; files, programs and settings stay. If an update fails or is cut off, everything is put back as it was. While it installs, a crane covers the desktop; the start after it shows turning gears, once.

## Build it

On GitHub: open **Actions**, choose **Build and publish the ISO**, and press **Run workflow**. The ISO then appears under **Releases**.

On your own Ubuntu 24.04 computer:

    sudo ./build.sh

| Path | What it holds |
| --- | --- |
| `packages.txt` | every package that goes in |
| `files/` | everything copied over the base system |
| `files/usr/share/meridian/layout.js` | the desktop layouts |
| `files/usr/bin/meridian-mixer` | Meridian Mixer: themes, light or dark, wallpapers, the boot screen editor |
| `files/usr/share/plasma/plasmoids/org.meridian.control/` | the Control Center |
| `files/usr/share/kwin/scripts/meridianlayouts/` | the window layouts |
| `files/usr/bin/meridian-welcome` | the Welcome program |
| `files/usr/share/plasma/plasmoids/org.meridian.today/` | the clock, with calendar, to-do list and focus timer |
| `files/usr/bin/meridian-backup` | Meridian Backup; `files/usr/lib/systemd/user/meridian-backup.timer` starts it every day |
| `files/usr/bin/meridian-recorder`, `meridian-clipboard`, `meridian-storage` | the screen recorder, the clipboard history and the clean-up; `files/usr/share/kglobalaccel/` has their keys |
| `files/usr/bin/meridian-access`, `meridian-restore`, `meridian-screentime` | Easy Access, Restore Points and Screen Time; `files/usr/libexec/meridian-screentime-watch` does the counting when it is turned on |
| `files/usr/bin/meridian-share`, `meridian-sticky`, `meridian-checkup` | Meridian Share, Sticky Notes and the Check-up |
| `files/usr/bin/meridian-sierra`, `tools/make-sierra.sh` | Sierra, the assistant that runs on the computer itself, and what builds its engine (llama.cpp) |
| `files/usr/bin/meridian-sierra-code` | Sierra Code: apps, tiny operating systems and real ones, made by asking for them |
| `files/usr/share/meridian/sierra/` | the look of its apps, the layer under its tiny operating systems (`os/`, letters by `tools/make-os-font.py`) and the installer settings of its real ones (`linux/`) |
| `files/usr/libexec/meridian-build-os` | builds a real operating system from a recipe of a few lines, without administrator rights |
| `files/usr/libexec/meridian-find` | finds files and settings for the start menu |
| `tools/make-startup-sounds.py` | makes the startup sound of every theme |
| `files/usr/lib/meridian/` | draws boot screens and writes them for Plymouth |
| `tools/` | draws the themes, icons, wallpapers, mouse pointers and ready-made boot screens, and makes the sound of the Media Center |
| `files/usr/bin/meridian-media` | the Media Center of the 7 style |
| `files/etc/calamares/` | the installer's settings and its Edition page; `files/usr/libexec/meridian-edition` sets the chosen edition up |
| `2b-warm.sh` | logs in once at build time, so the first login need not prepare everything |
| `VERSION-NAME` | the full name of this version: "Meridian OS 3.0" |
| `VERSION` | the version number; a release must have a higher one than the last, or Mixer does not offer it |
| `tools/make-update.py`, `update/after` | make the update file of a release, and what runs after it is installed |
| `files/usr/libexec/meridian-update` | looks for, downloads and installs an update |
| `files/usr/lib/meridian/workscreen.py`, `files/usr/libexec/meridian-install-screen` | the crane while updating or installing |
| `files/usr/share/meridian/gears/`, `tools/make-gears.js`, `files/usr/libexec/meridian-gears` | the gears of the first start after it; design in `design/update-animations/` |
| `design/3.0/` | the logo as drawings: the M with a dot, and the mountains as the second one |
| `tools/make-mountain-wallpapers.py`, `tools/make-peaks.js`, `tools/make-peaks.py` | draw the wallpapers and the boot screen pictures of 3.0; `tools/make-m.js` the large M of 3.1 |
| `gen/logo.js` | the logo, the M with a dot; `node gen/art.js logo` draws its pictures |
| `gen/icons.js` | draws the icons of the apps, one set for light and one for dark |
| `gen/art.js`, `gen/theme.py` | draw the icons and wallpapers, write the colours and window frames |
| `files-iso/` | the start menu shown by the USB stick |
| `test-boot.sh bios\|uefi\|secure` | starts the image in QEMU |

Ubuntu is a trademark of Canonical. Meridian OS is not made or endorsed by Canonical, Apple or Microsoft.
