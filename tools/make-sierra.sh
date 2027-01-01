#!/bin/bash
# The engine of Sierra (files/usr/bin/meridian-sierra): llama.cpp, for the processor, with a version for each kind of processor.   tools/make-sierra.sh OUTDIR
# Built once; the version is fixed here, so that the same source gives the same system.
set -euo pipefail
TAG=v1.3.0 COMMIT=f1abd29bce8675f9c57a8d970e8a520b37f87b2a
O=$1; [ "$(cat "$O/made" 2>/dev/null)" = "$COMMIT" ] && exit 0
B=${SIERRA_BUILD:-$O.build}; mkdir -p "$B"
[ "$(git -C "$B/src" rev-parse HEAD 2>/dev/null)" = $COMMIT ] || { rm -rf "$B/src"; git -c advice.detachedHead=false clone -q --depth 1 -b $TAG https://github.com/ggml-org/llama.cpp "$B/src"; }
[ "$(git -C "$B/src" rev-parse HEAD)" = $COMMIT ] || { echo "llama.cpp $TAG is not what it was"; exit 1; }
cmake -S "$B/src" -B "$B/b" -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DGGML_BACKEND_DL=ON -DGGML_CPU_ALL_VARIANTS=ON -DGGML_NATIVE=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF \
  -DLLAMA_BUILD_APP=OFF -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_IS_DEV=OFF -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON '-DCMAKE_INSTALL_RPATH=$ORIGIN' >/dev/null
ninja -C "$B/b" llama-server >/dev/null
rm -rf "$O"; mkdir -p "$O"
cp "$B/b/bin/llama-server" "$B"/b/bin/libggml-cpu-*.so "$B"/b/bin/libllama-server-impl.so "$O/"
for f in "$B"/b/bin/lib*.so.[0-9]; do cp -L "$f" "$O/"; done   # under the names the programs ask for
strip --strip-unneeded "$O"/llama-server "$O"/*.so*
cp "$B/src/LICENSE" "$O/LICENSE"
! ldd "$O/llama-server" | grep "not found\|$B" || { echo "the engine of Sierra lacks something"; exit 1; }
"$O/llama-server" --version >/dev/null 2>&1 || { echo "the engine of Sierra does not start"; exit 1; }
echo $COMMIT > "$O/made"
