#!/bin/bash
# Boot the ISO in a virtual machine: test-boot.sh bios|uefi|secure  (window opens if a display is available)
set -euo pipefail
cd "$(dirname "$0")"; ISO=${ISO:-$PWD/meridian-os-$(cat VERSION)-amd64.iso}; W=$(mktemp -d); O=/usr/share/OVMF; A=()
[ -w /dev/kvm ] && A+=(-enable-kvm -cpu host) || A+=(-accel tcg,thread=multi -cpu "${CPU:-Nehalem}")
case ${1:-bios} in
  uefi) cp $O/OVMF_VARS_4M.fd "$W/v"; A+=(-machine q35 -drive "if=pflash,format=raw,readonly=on,file=$O/OVMF_CODE_4M.fd" -drive "if=pflash,format=raw,file=$W/v");;
  secure) cp $O/OVMF_VARS_4M.ms.fd "$W/v"; A+=(-machine q35,smm=on -global driver=cfi.pflash01,property=secure,value=on -drive "if=pflash,format=raw,readonly=on,file=$O/OVMF_CODE_4M.ms.fd" -drive "if=pflash,format=raw,file=$W/v");;
esac
# presented as a USB stick, the way it is really used
exec qemu-system-x86_64 "${A[@]}" -m "${MEM:-4096}" -smp 4 -device qemu-xhci -drive "if=none,id=stick,format=raw,readonly=on,file=$ISO" -device usb-storage,drive=stick \
  -device usb-tablet -vga none -device virtio-vga,xres=1440,yres=900 -nic user,model=virtio-net-pci ${QEMU_EXTRA:-}
