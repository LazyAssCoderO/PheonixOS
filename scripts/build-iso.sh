#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(pwd)"
WORK_DIR="$REPO_ROOT/build/iso_work"
ROOTFS="$WORK_DIR/rootfs"
ISO_DIR="$WORK_DIR/iso"
OUT_ISO="$REPO_ROOT/build/lunariaglass-wine-amd64.iso"

echo "[1/5] Preparing directories..."
rm -rf "$WORK_DIR"
mkdir -p "$ROOTFS" "$ISO_DIR/boot/grub" "$REPO_ROOT/build"

echo "[2/5] Downloading Alpine minirootfs..."
ALPINE_VER="3.20"
ALPINE_FULL="3.20.3"
wget -nv "https://dl-cdn.alpinelinux.org/alpine/v${ALPINE_VER}/releases/x86_64/alpine-minirootfs-${ALPINE_FULL}-x86_64.tar.gz" -O "$WORK_DIR/alpine.tar.gz"
tar -xzf "$WORK_DIR/alpine.tar.gz" -C "$ROOTFS"

echo "[3/5] Installing packages inside Alpine rootfs..."
cp /etc/resolv.conf "$ROOTFS/etc/resolv.conf"
cat << EOF > "$ROOTFS/etc/apk/repositories"
https://dl-cdn.alpinelinux.org/alpine/v${ALPINE_VER}/main
https://dl-cdn.alpinelinux.org/alpine/v${ALPINE_VER}/community
EOF

mount --bind /dev "$ROOTFS/dev"
mount -t proc proc "$ROOTFS/proc"
mount -t sysfs sys "$ROOTFS/sys"

cleanup() {
  umount -lf "$ROOTFS/dev" 2>/dev/null || true
  umount -lf "$ROOTFS/proc" 2>/dev/null || true
  umount -lf "$ROOTFS/sys" 2>/dev/null || true
}
trap cleanup EXIT

chroot "$ROOTFS" /bin/sh -c '
  apk update && \
  apk add --no-cache linux-lts xorg-server xf86-video-fbdev xf86-input-libinput xinit openbox python3 python3-tkinter font-dejavu
'

echo "[4/5] Copying LunariaGlass UI and configuring auto-start..."
mkdir -p "$ROOTFS/opt/lunariaglass"
if [ -d "$REPO_ROOT/os-shell" ]; then
  cp -r "$REPO_ROOT/os-shell/." "$ROOTFS/opt/lunariaglass/"
fi

cat << 'EOF' > "$ROOTFS/root/.xinitrc"
#!/bin/sh
xsetroot -solid "#070b16"
openbox &
if [ -f /opt/lunariaglass/lunaria_shell.py ]; then
  exec python3 /opt/lunariaglass/lunaria_shell.py
fi
exec xterm
EOF
chmod +x "$ROOTFS/root/.xinitrc"

cat << 'EOF' > "$ROOTFS/root/.profile"
if [ -z "$DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then
  exec startx -- -nocursor
fi
EOF

sed -i 's|^tty1::respawn:.*|tty1::respawn:/sbin/getty -n -l /bin/sh 38400 tty1|' "$ROOTFS/etc/inittab"

umount -lf "$ROOTFS/dev" 2>/dev/null || true
umount -lf "$ROOTFS/proc" 2>/dev/null || true
umount -lf "$ROOTFS/sys" 2>/dev/null || true

echo "[5/5] Building bootable ISO..."
cp "$ROOTFS/boot/vmlinuz-lts" "$ISO_DIR/boot/vmlinuz"
cp "$ROOTFS/boot/initramfs-lts" "$ISO_DIR/boot/initramfs"
mksquashfs "$ROOTFS" "$ISO_DIR/boot/rootfs.sfs" -comp gzip -b 256K -e boot

cat << 'EOF' > "$ISO_DIR/boot/grub/grub.cfg"
set timeout=2
set default=0

menuentry "LunariaGlass OS (Alpine Lightweight)" {
    linux /boot/vmlinuz root=/dev/ram0 ramdisk_size=524288
    initrd /boot/initramfs
}
EOF

grub-mkrescue -o "$OUT_ISO" "$ISO_DIR"
echo "Done: $OUT_ISO"
