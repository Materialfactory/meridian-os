#!/bin/bash
# Stage 2: put the Meridian look and settings on top of the base
set -euo pipefail
cd "$(dirname "$0")"; WORK=${WORK:-/var/tmp/meridian}; R=$WORK/root; V=${MERIDIAN_VERSION:-$(cat VERSION)}; N=$(cat VERSION-NAME)
trap 'umount -l "$R/dev/pts" "$R/dev" "$R/proc" "$R/sys" 2>/dev/null || true' EXIT
mount --bind /dev "$R/dev"; mount --bind /dev/pts "$R/dev/pts"; mount -t proc proc "$R/proc"; mount -t sysfs sys "$R/sys"
cr() { chroot "$R" env -i HOME=/root PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C DEBIAN_FRONTEND=noninteractive "$@"; }
rm -rf "$R/usr/share/icons/MeridianDark" "$R/usr/share/plymouth/themes/meridian"   # links and pictures of an earlier run
cp -r --no-preserve=ownership files/. "$R/"
sed -i "s/@VERSION@/$V/g; s/@NAME@/$N/g" "$R/etc/skel/Desktop/Read me.txt" "$R/etc/calamares/branding/meridian/branding.desc"
style/build.sh "$R/usr/lib/x86_64-linux-gnu/qt5/plugins/styles/libmeridianstyle.so"
python3 tools/patch-appmenu.py "$R"
rm -f "$R/etc/apt/preferences.d/no-snap"; cr dpkg --add-architecture i386   # everything that installs on Ubuntu installs here
mkdir -p "$R/var/lib/snapd/desktop/applications" "$R/var/lib/flatpak/exports/share/applications"   # watched by the start menu from the beginning
tools/make-sierra.sh "${SIERRA:-$WORK/sierra}"; rm -rf "$R/usr/lib/meridian-sierra"; cp -r --no-preserve=ownership "${SIERRA:-$WORK/sierra}" "$R/usr/lib/meridian-sierra"
for m in light dark mac 11 10 ubuntu 7 98 31 v10 v12 v14 v20 v21 v24; do
  L=$R/usr/share/plasma/look-and-feel/org.meridian.$m/contents
  case $m in light|dark) mix='var mix = 1, look = "default";';; v2?) mix='var mix = 1, look = "v2";';; v1?) mix='var mix = 1, look = "v1";';; *) mix="var mix = 2, look = \"$m\";";; esac
  mkdir -p "$L/layouts" "$L/previews"; { echo "$mix"; cat files/usr/share/meridian/layout.js; } > "$L/layouts/org.kde.plasma.desktop-layout.js"
  case $m in light|dark) p=default;; *) p=$m;; esac
  cp "files/usr/share/meridian/themes/preview-$p.png" "$L/previews/preview.png"
done
{ cat files/usr/share/color-schemes/MeridianDark.colors | sed '/^\[General\]/,/^$/d; /^\[KDE\]/,$d'
  printf '\n[General]\nColorScheme=MeridianDark\nfont=Inter,10,-1,5,50,0,0,0,0,0\nmenuFont=Inter,10,-1,5,50,0,0,0,0,0\ntoolBarFont=Inter,10,-1,5,50,0,0,0,0,0\nsmallestReadableFont=Inter,9,-1,5,50,0,0,0,0,0\nfixed=JetBrains Mono,10,-1,5,50,0,0,0,0,0\nBrowserApplication=org.kde.falkon.desktop\n\n[WM]\nactiveFont=Inter,10,-1,5,57,0,0,0,0,0\n\n[Icons]\nTheme=MeridianDark\n\n[KDE]\nLookAndFeelPackage=org.meridian.dark\nSingleClick=false\nwidgetStyle=Meridian\n'
} > "$R/etc/xdg/kdeglobals"
# the dark icon set shares the light set's icons, apart from the logo, which is white there
ln -sfn ../Meridian/places "$R/usr/share/icons/MeridianDark/places"
for f in "$R"/usr/share/icons/Meridian/apps/scalable/*.svg; do n=${f##*/}; [ -e "$R/usr/share/icons/MeridianDark/apps/scalable/$n" ] || ln -s "../../../Meridian/apps/scalable/$n" "$R/usr/share/icons/MeridianDark/apps/scalable/$n"; done
printf 'DISTRIB_ID=Meridian\nDISTRIB_RELEASE=%s\nDISTRIB_CODENAME=noble\nDISTRIB_DESCRIPTION="%s"\n' "$V" "$N" > "$R/etc/lsb-release"
chmod -x "$R"/etc/update-motd.d/* 2>/dev/null || true
rm -f "$R/usr/share/applications/calamares.desktop"
# the password screen needs the safe drawing settings too
grep -q meridian "$R/etc/pam.d/sddm-greeter" || echo 'session optional        pam_env.so envfile=/run/meridian/graphics.env' >> "$R/etc/pam.d/sddm-greeter"
# identity (diverted, so base-files updates do not undo it)
cr dpkg-divert --quiet --local --no-rename --divert /usr/lib/os-release.ubuntu --add /usr/lib/os-release
cat > "$R/usr/lib/os-release" <<O
PRETTY_NAME="$N"
NAME="Meridian OS"
VERSION_ID="$V"
VERSION="$V"
VERSION_CODENAME=noble
ID=meridian
ID_LIKE="ubuntu debian"
UBUNTU_CODENAME=noble
LOGO=meridian-logo
O
printf '%s \\n \\l\n\n' "$N" > "$R/etc/issue"
echo meridian > "$R/etc/hostname"; printf '127.0.0.1 localhost\n127.0.1.1 meridian\n' > "$R/etc/hosts"
mkdir -p "$R/etc/netplan"; printf 'network:\n  version: 2\n  renderer: NetworkManager\n' > "$R/etc/netplan/01-network-manager.yaml"; chmod 600 "$R/etc/netplan/01-network-manager.yaml"
cr locale-gen en_US.UTF-8 >/dev/null; cr update-locale LANG=en_US.UTF-8
cr update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth /usr/share/plymouth/themes/meridian/meridian.plymouth 200 >/dev/null
cr update-alternatives --set default.plymouth /usr/share/plymouth/themes/meridian/meridian.plymouth
# sddm: wait for the graphics driver (meridian-graphics), not for every device
sed '/systemd-udev-settle/d' "$R/usr/lib/systemd/system/sddm.service" > "$R/etc/systemd/system/sddm.service"
# the clock and the names of the network: after the screen, not before it
for n in timesyncd resolved; do sed -e 's/^\(Before=.*\)sysinit\.target /\1/' -e 's/^WantedBy=.*/WantedBy=multi-user.target/' -e '0,/^After=/s//After=display-manager.service /' "$R/usr/lib/systemd/system/systemd-$n.service" > "$R/etc/systemd/system/systemd-$n.service"; rm -f "$R/etc/systemd/system/sysinit.target.wants/systemd-$n.service"; done
cr systemctl enable systemd-timesyncd systemd-resolved >/dev/null 2>&1
cr systemctl enable --force sddm NetworkManager bluetooth >/dev/null 2>&1; cr systemctl set-default graphical.target
cr systemctl mask alsa-restore alsa-state >/dev/null 2>&1
cr systemctl enable meridian-update-recover meridian-boot-sound meridian-graphics meridian-later.timer meridian-gears power-profiles-daemon thermald earlyoom >/dev/null 2>&1
# not needed to reach the desktop: started later (meridian-later) or when something asks for them
cr systemctl disable console-setup rsyslog dmesg e2scrub_reap ua-reboot-cmds ubuntu-advantage unattended-upgrades udisks2 accounts-daemon casper-md5check ufw >/dev/null 2>&1
ln -sf /usr/lib/systemd/system/rsyslog.service "$R/etc/systemd/system/syslog.service"   # its socket looks for it by this name
cr systemctl disable systemd-networkd-wait-online NetworkManager-wait-online networkd-dispatcher motd-news.timer >/dev/null 2>&1 || true
# Meridian Mixer needs this one to set the boot screen; without it the build must not go on
[ -u "$R/usr/bin/pkexec" ] || { echo "pkexec is missing"; exit 1; }
# the boot screen as it comes; Meridian Mixer replaces it
rm -rf "$R/var/lib/meridian/boot"; cr python3 -I -c 'import json, sys; sys.path.insert(0, "/usr/lib/meridian"); import bootfiles as b; b.write(b.check(json.load(open("/usr/share/meridian/boot-screens/default.json"))), boot=False)'
touch "$R/var/lib/meridian/version-3" "$R/var/lib/meridian/version-3.1"   # update/after: this one started with 3.1
cr fc-cache -f; cr update-initramfs -u -k all
# leave no trace of the build machine
rm -f "$R/usr/sbin/policy-rc.d" "$R"/var/log/*.log "$R"/var/log/apt/* "$R/root/.bash_history"
rm -rf "$R"/var/lib/apt/lists/* "$R"/tmp/* "$R"/var/tmp/* "$R"/var/cache/apt/*.bin
# nothing to rebuild at the first start
cr ldconfig; cr systemd-hwdb update >/dev/null 2>&1 || true; cr journalctl --update-catalog >/dev/null 2>&1 || true
touch "$R/etc/.updated" "$R/var/.updated"
: > "$R/etc/machine-id"; rm -f "$R/var/lib/dbus/machine-id"; ln -sf /etc/machine-id "$R/var/lib/dbus/machine-id"
ln -sf ../run/systemd/resolve/stub-resolv.conf "$R/etc/resolv.conf"
echo STAGE2-OK
