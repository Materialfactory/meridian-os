#!/bin/bash
# Stage 2b: log in once at build time and keep the desktop's compiled code, so nobody's first login has to compile it.
# Each cached file records the time stamp of its source, so after an update the desktop simply compiles that file again.
set -euo pipefail
cd "$(dirname "$0")"; WORK=${WORK:-/var/tmp/meridian}; R=$WORK/root; O=$WORK/warm; L=$O/live; D=:71
stop() {
  set +e   # tidying up never fails the build: a program may end by itself just before it is stopped
  for p in $(ls /proc | grep -E '^[0-9]+$'); do [ "$(readlink /proc/$p/root 2>/dev/null)" = "$L" ] && kill -9 "$p" 2>/dev/null; done
  [ -n "${X:-}" ] && kill "$X" 2>/dev/null; sleep 1
  for m in tmp/.X11-unix dev/shm dev/pts dev proc sys run ""; do umount -l "$L/$m" 2>/dev/null; done; umount -l "$O" 2>/dev/null; true
}
trap stop EXIT
# whole-second time stamps, like the finished image has
find "$R/usr/share" "$R/usr/lib/x86_64-linux-gnu/qt5" -name '*.qml' -o -name '*.js' | while IFS= read -r f; do t=$(stat -c %.Y "$f"); case $t in *.000000000) ;; *) touch -d "@${t%.*}" "$f";; esac; done
rm -rf "$R/etc/skel/.cache"
mkdir -p "$O"; mount -t tmpfs warm "$O"; mkdir -p "$O"/{up,wk,live}; mount -t overlay warm -o "lowerdir=$R,upperdir=$O/up,workdir=$O/wk" "$L"
mount --bind /dev "$L/dev"; mount --bind /dev/pts "$L/dev/pts"; mount -t tmpfs t "$L/dev/shm"; mount -t proc p "$L/proc"; mount -t sysfs s "$L/sys"; mount -t tmpfs t "$L/run"
mkdir -p /tmp/.X11-unix "$L/tmp/.X11-unix"; mount --bind /tmp/.X11-unix "$L/tmp/.X11-unix"
Xvfb $D -screen 0 1440x900x24 -ac +extension GLX >/dev/null 2>&1 & X=$!
chroot "$L" sh -c 'useradd -m -s /bin/bash -u 1000 guest; mkdir -p /run/user/1000; chown guest /run/user/1000; chmod 700 /run/user/1000; dbus-uuidgen > /etc/machine-id'
# env -i: settings of the build machine (GitHub sets XDG_CONFIG_HOME) must not get in
as() { chroot "$L" env -i PATH=/usr/local/bin:/usr/bin:/bin su guest -c "export XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=5 DISPLAY=$D XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus LANG=en_US.UTF-8 XDG_DATA_DIRS=/usr/share/plasma:/usr/local/share/:/usr/share/ XDG_CONFIG_DIRS=/etc/xdg HOME=/home/guest LIBGL_ALWAYS_SOFTWARE=1; cd; $*"; }
as "exec dbus-daemon --session --address=unix:path=/run/user/1000/bus --nofork --nopidfile" >/dev/null 2>&1 &
sleep 2; as "exec startplasma-x11" >"$O/desktop.log" 2>&1 &
n=0; until [ "$(as 'xprop -root _NET_WORKAREA' 2>/dev/null | grep -cE '0, 0, 1440, 8[0-9]+')" = 1 ] || [ $n -gt 60 ]; do sleep 2; n=$((n+1)); done
[ $n -le 60 ] || { echo "The desktop did not start:"; tail -40 "$O/desktop.log"; exit 1; }
sleep 15
as "qdbus org.kde.kglobalaccel /component/plasmashell org.kde.kglobalaccel.Component.invokeShortcut 'activate application launcher'" >/dev/null 2>&1 || true; sleep 5
for c in "krunner" "systemsettings" "plasma-discover" "plasma-systemmonitor" "ksplashqml org.meridian.dark --test" "sddm-greeter --test-mode --theme /usr/share/sddm/themes/breeze"; do as "timeout 15 $c" >/dev/null 2>&1 & done; wait %4 %5 %6 %7 %8 %9 2>/dev/null || true
as "timeout 12 /usr/lib/x86_64-linux-gnu/libexec/kscreenlocker_greet --testing" >/dev/null 2>&1 || true
H=$L/home/guest; K=$R/etc/skel; mkdir -p "$K/.cache" "$K/.config"
(cd "$H/.cache"; find . -type d -name qmlcache -print0 | tar -c --null -T - ; ) | tar -x -C "$K/.cache"
cp -p "$H"/.cache/ksycoca5* "$H/.cache/plasma-svgelements" "$K/.cache/"
cp "$H/.config/kconf_updaterc" "$K/.config/"
G=$R/var/lib/sddm/.cache; mkdir -p "$G"
[ -d "$K/.cache/sddm-greeter" ] && { rm -rf "$G/sddm-greeter"; mv "$K/.cache/sddm-greeter" "$G/"; }
chown -R root:root "$K/.cache" "$K/.config"; chroot "$R" chown -R sddm:sddm /var/lib/sddm/.cache
find "$K/.cache" "$G" -name '*.qmlc' | sed 's#/qmlcache.*##' | sort | uniq -c
[ "$(find "$K/.cache/plasmashell" -name '*.qmlc' | wc -l)" -gt 150 ] || { echo "The desktop did not start"; exit 1; }
echo STAGE2B-OK
