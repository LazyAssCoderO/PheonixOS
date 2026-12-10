#!/usr/bin/env bash
set -euo pipefail

WORK_DIR="$(pwd)/build/iso_work"
CHROOT_DIR="$WORK_DIR/chroot"
ISO_DIR="$WORK_DIR/iso"
OUT_ISO="$(pwd)/build/lunariaglass-wine-amd64.iso"

rm -rf "$WORK_DIR"
mkdir -p "$CHROOT_DIR" "$ISO_DIR/boot/grub" "$(pwd)/build"

# 1. Bootstrap minimal Ubuntu 24.04 (noble) base system
debootstrap --arch=amd64 noble "$CHROOT_DIR" http://archive.ubuntu.com/ubuntu/

# 2. Configure APT sources for universe (needed for openbox, picom, wine)
cat << 'EOF' > "$CHROOT_DIR/etc/apt/sources.list"
deb http://archive.ubuntu.com/ubuntu/ noble main restricted universe multiverse
deb http://archive.ubuntu.com/ubuntu/ noble-updates main restricted universe multiverse
deb http://security.ubuntu.com/ubuntu/ noble-security main restricted universe multiverse
EOF

# Prevent daemons from trying to start during chroot install
cat << 'EOF' > "$CHROOT_DIR/usr/sbin/policy-rc.d"
#!/bin/sh
exit 101
EOF
chmod +x "$CHROOT_DIR/usr/sbin/policy-rc.d"

mount --bind /dev "$CHROOT_DIR/dev"
mount --bind /dev/pts "$CHROOT_DIR/dev/pts"
mount -t proc proc "$CHROOT_DIR/proc"
mount -t sysfs sys "$CHROOT_DIR/sys"

cleanup() {
  umount -lf "$CHROOT_DIR/dev/pts" 2>/dev/null || true
  umount -lf "$CHROOT_DIR/dev" 2>/dev/null || true
  umount -lf "$CHROOT_DIR/proc" 2>/dev/null || true
  umount -lf "$CHROOT_DIR/sys" 2>/dev/null || true
}
trap cleanup EXIT

export DEBIAN_FRONTEND=noninteractive

chroot "$CHROOT_DIR" apt-get update
chroot "$CHROOT_DIR" apt-get install -y --no-install-recommends \
  linux-image-generic \
  live-boot \
  xserver-xorg-core \
  xserver-xorg-video-fbdev \
  xserver-xorg-video-vesa \
  xserver-xorg-input-all \
  xinit \
  openbox \
  picom \
  python3 \
  python3-tk \
  wine \
  wget \
  ca-certificates \
  fonts-dejavu-core

rm -f "$CHROOT_DIR/usr/sbin/policy-rc.d"

# 3. Install LunariaGlass OS shell & auto-login on tty1
mkdir -p "$CHROOT_DIR/opt/lunariaglass"
cp -r os-shell/* "$CHROOT_DIR/opt/lunariaglass/"

cat << 'EOF' > "$CHROOT_DIR/etc/skel/.xinitrc"
#!/bin/sh
xsetroot -solid "#070b16"
picom --backend xrender -b 2>/dev/null || true
openbox &
exec python3 /opt/lunariaglass/lunaria_shell.py
EOF
chmod +x "$CHROOT_DIR/etc/skel/.xinitrc"

cat << 'EOF' > "$CHROOT_DIR/etc/skel/.bash_profile"
if [ -z "$DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then
  exec startx -- -nocursor
fi
EOF

# Create live user 'lunaria' with passwordless sudo and auto-login
chroot "$CHROOT_DIR" useradd -m -s /bin/bash -G sudo lunaria || true
echo "lunaria:lunaria" | chroot "$CHROOT_DIR" chpasswd
echo "lunaria ALL=(ALL) NOPASSWD:ALL" > "$CHROOT_DIR/etc/sudoers.d/lunaria"
chmod 0440 "$CHROOT_DIR/etc/sudoers.d/lunaria"

mkdir -p "$CHROOT_DIR/etc/systemd/system/getty@tty1.service.d"
cat << 'EOF' > "$CHROOT_DIR/etc/systemd/system/getty@tty1.service.d/override.conf"
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin lunaria --noclear %I $TERM
EOF

# 4. Copy kernel & initrd to ISO live folder and squash rootfs
mkdir -p "$ISO_DIR/live"
cp "$CHROOT_DIR"/boot/vmlinuz-* "$ISO_DIR/live/vmlinuz"
cp "$CHROOT_DIR"/boot/initrd.img-* "$ISO_DIR/live/initrd"

mksquashfs "$CHROOT_DIR" "$ISO_DIR/live/filesystem.squashfs" -comp xz -e boot

cat << 'EOF' > "$ISO_DIR/boot/grub/grub.cfg"
set timeout=2
set default=0

menuentry "LunariaGlass OS (Liquid Glass + Wine)" {
    linux /live/vmlinuz boot=live quiet splash
    initrd /live/initrd
}
EOF

grub-mkrescue -o "$OUT_ISO" "$ISO_DIR"
echo "ISO built successfully at $OUT_ISO"
