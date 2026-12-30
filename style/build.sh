#!/bin/bash
# style/build.sh OUT.so : needs g++, pkg-config and qtbase5-dev of the same Ubuntu release
set -euo pipefail
O=$(realpath -m "$1"); cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -r "$T"' EXIT
"$(pkg-config --variable=host_bins Qt5Core)/moc" $(pkg-config --cflags Qt5Widgets) -I. meridianstyle.cpp -o "$T/meridianstyle.moc"
mkdir -p "$(dirname "$O")"
g++ -O2 -fPIC -shared -std=c++17 -fvisibility=hidden -DQT_NO_DEBUG -DQT_PLUGIN -I"$T" -I. $(pkg-config --cflags Qt5Widgets) meridianstyle.cpp -o "$O" -Wl,--as-needed -Wl,-z,now -s $(pkg-config --libs Qt5Widgets)
