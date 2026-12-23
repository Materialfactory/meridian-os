#!/bin/bash
# Stage 1: Ubuntu 24.04 base plus packages, into $WORK/root
set -euo pipefail
cd "$(dirname "$0")"; WORK=${WORK:-/var/tmp/meridian}; R=$WORK/root; M=http://archive.ubuntu.com/ubuntu
mkdir -p "$WORK"
[ -e "$R/etc/passwd" ] || debootstrap --arch=amd64 noble "$R" $M
cat > "$R/etc/apt/sources.list" <<L
deb $M noble main restricted universe multiverse
deb $M noble-updates main restricted universe multiverse
deb http://security.ubuntu.com/ubuntu noble-security main restricted universe multiverse
L
printf 'Package: snapd\nPin: release *\nPin-Priority: -10\n' > "$R/etc/apt/preferences.d/no-snap"
printf '#!/bin/sh\nexit 101\n' > "$R/usr/sbin/policy-rc.d"; chmod +x "$R/usr/sbin/policy-rc.d"
rm -f "$R/etc/resolv.conf"; cat /etc/resolv.conf > "$R/etc/resolv.conf"
trap 'umount -l "$R/dev/pts" "$R/dev" "$R/proc" "$R/sys" 2>/dev/null || true' EXIT
mount --bind /dev "$R/dev"; mount --bind /dev/pts "$R/dev/pts"; mount -t proc proc "$R/proc"; mount -t sysfs sys "$R/sys"
cr() { chroot "$R" env -i HOME=/root PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C DEBIAN_FRONTEND=noninteractive "$@"; }
cr apt-get update
cr apt-get -y dist-upgrade
cr apt-get -y --no-install-recommends install $(grep -v '^#' packages.txt)
cr apt-get clean
echo STAGE1-OK
