#!/bin/bash
# Stage 3: compress the system and write a hybrid ISO (BIOS + UEFI, Secure Boot capable)
set -euo pipefail
cd "$(dirname "$0")"; WORK=${WORK:-/var/tmp/meridian}; R=$WORK/root; T=$WORK/iso; OUT=${OUT:-$PWD/meridian-os-2.0-amd64.iso}
rm -rf "$T"; mkdir -p "$T"/{casper,.disk,boot/grub/fonts,boot/grub/i386-pc,EFI/boot}
cp "$(ls "$R"/boot/vmlinuz-* | sort -V | tail -1)" "$T/casper/vmlinuz"; cp "$(ls "$R"/boot/initrd.img-* | sort -V | tail -1)" "$T/casper/initrd"
chroot "$R" dpkg-query -W --showformat='${Package} ${Version}\n' > "$T/casper/filesystem.manifest"
du -sx --block-size=1 "$R" | cut -f1 > "$T/casper/filesystem.size"
mksquashfs "$R" "$T/casper/filesystem.squashfs" -noappend -quiet -no-progress -comp zstd -Xcompression-level "${ZSTD:-19}" -b "${BLOCK:-256K}" -wildcards -e 'boot/vmlinuz*' 'boot/initrd*' 'proc/*' 'sys/*' 'dev/*' 'run/*'
echo "Meridian OS 2.0 - Release amd64" > "$T/.disk/info"
cp -r files-iso/. "$T/"
convert files/usr/share/plymouth/themes/meridian/logo.png -trim +repage -resize 104x "$T/boot/grub/theme/logo.png"
cp /usr/share/grub/unicode.pf2 "$T/boot/grub/fonts/"
convert files/usr/share/wallpapers/MeridianHorizon/contents/images_dark/2560x1600.png -resize 1280x800^ -gravity south -extent 1280x800 -define png:color-type=2 -depth 8 -interlace none "$T/boot/grub/bg.png"
cat > "$T/boot/grub/grub.cfg" <<'G'
set timeout=3
set default=0
loadfont /boot/grub/fonts/unicode.pf2
insmod all_video
insmod gfxterm
insmod png
set gfxmode=1280x800,1024x768,auto
terminal_output gfxterm
insmod gfxmenu
set theme=/boot/grub/theme/theme.txt
export theme
menuentry "Start Meridian OS" {
  set gfxpayload=keep
  linux /casper/vmlinuz boot=casper noprompt fsck.mode=skip quiet splash ---
  initrd /casper/initrd
}
menuentry "Start Meridian OS (safe graphics)" {
  linux /casper/vmlinuz boot=casper noprompt fsck.mode=skip nomodeset ---
  initrd /casper/initrd
}
menuentry "Check this USB stick, then start" {
  linux /casper/vmlinuz boot=casper noprompt quiet splash ---
  initrd /casper/initrd
}
menuentry "Start with boot messages shown" {
  linux /casper/vmlinuz boot=casper noprompt fsck.mode=skip console=tty0 console=ttyS0,115200 systemd.log_target=console ---
  initrd /casper/initrd
}
G
G=$R/usr/lib/grub
cp "$G"/i386-pc/*.{mod,lst} "$T/boot/grub/i386-pc/"
grub-mkimage -d "$G/i386-pc" -O i386-pc-eltorito -p /boot/grub -o "$T/boot/grub/i386-pc/eltorito.img" biosdisk iso9660 part_gpt part_msdos normal linux search configfile
SHIM=$R/usr/lib/shim/shimx64.efi.signed.latest
cp -L "$SHIM" "$T/EFI/boot/bootx64.efi"; cp "$R/usr/lib/shim/mmx64.efi" "$T/EFI/boot/"; cp "$G/x86_64-efi-signed/gcdx64.efi.signed" "$T/EFI/boot/grubx64.efi"
rm -f "$WORK/efi.img"; truncate -s 8M "$WORK/efi.img"; mkfs.vfat -n MERIDIANEFI "$WORK/efi.img" >/dev/null
mmd -i "$WORK/efi.img" ::EFI ::EFI/BOOT; mcopy -i "$WORK/efi.img" "$T"/EFI/boot/* ::EFI/BOOT/
(cd "$T"; find . -type f ! -name md5sum.txt ! -name eltorito.img -print0 | xargs -0 md5sum > md5sum.txt)
xorriso -as mkisofs -quiet -r -V MERIDIAN_2_0 -J -joliet-long -iso-level 3 \
  --grub2-mbr "$G/i386-pc/boot_hybrid.img" --protective-msdos-label -partition_cyl_align off -partition_offset 16 --mbr-force-bootable \
  -append_partition 2 28732ac11ff8d211ba4b00a0c93ec93b "$WORK/efi.img" -appended_part_as_gpt \
  -c /boot.catalog -b /boot/grub/i386-pc/eltorito.img -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
  -eltorito-alt-boot -e --interval:appended_partition_2:all:: -no-emul-boot -o "$OUT" "$T"
(cd "$(dirname "$OUT")"; sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256"); ls -lh "$OUT"; echo STAGE3-OK
