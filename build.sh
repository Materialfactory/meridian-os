#!/bin/bash
# Build Meridian OS from scratch. Needs root on Ubuntu 24.04, about 12 GB free, and an internet connection.
set -euo pipefail
cd "$(dirname "$0")"
[ "$(id -u)" = 0 ] || { echo "Run this with sudo."; exit 1; }
apt-get install -y --no-install-recommends debootstrap squashfs-tools xorriso mtools dosfstools grub-common imagemagick xvfb g++ pkg-config qtbase5-dev
./1-base.sh
./2-brand.sh
./2b-warm.sh
./3-iso.sh
