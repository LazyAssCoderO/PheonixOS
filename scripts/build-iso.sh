#!/usr/bin/env bash
set -euo pipefail

mkdir -p build/lb
cd build/lb

# Build native Ubuntu 24.04 (noble) 64-bit Live system so debootstrap/chroot succeeds cleanly
lb config \
  --mode ubuntu \
  --architecture amd64 \
  --distribution noble \
  --binary-images iso-hybrid \
  --bootappend-live "boot=live components quiet splash" \
  --archive-areas "main universe multiverse restricted" \
  --apt-recommends false \
  --memtest none \
  --iso-application "LunariaGlass OS" \
  --iso-volume "LUNARIAGLASS"

# Package list: Minimal Xorg + Openbox + Python3/Tk + Wine + Audio + Network
mkdir -p config/package-lists
cat << 'EOF' > config/package-lists/lunariaglass.list.chroot
ubuntu-standard
casper
lupin-casper
discover
laptop-detect
os-prober
linux-generic
xserver-xorg-core
xserver-xorg-video-all
xserver-xorg-input-all
xinit
openbox
picom
pulseaudio
alsa-utils
network-manager
python3
python3-tk
python3-pil
python3-pil.imagetk
wine
wine64
wget
curl
ca-certificates
fonts-dejavu-core
EOF

# Copy custom LunariaGlass UI shell and autostart hooks
mkdir -p config/includes.chroot/opt/lunariaglass
cp -r ../../os-shell/* config/includes.chroot/opt/lunariaglass/

mkdir -p config/includes.chroot/etc/skel
cat << 'EOF' > config/includes.chroot/etc/skel/.xinitrc
#!/bin/sh
xsetroot -solid "#080c18"
picom --backend xrender --fade-in-step=0.08 --fade-out-step=0.08 -b 2>/dev/null || true
openbox &
exec python3 /opt/lunariaglass/lunaria_shell.py
EOF
chmod +x config/includes.chroot/etc/skel/.xinitrc

cat << 'EOF' > config/includes.chroot/etc/skel/.bash_profile
if [ -z "$DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then
  exec startx -- -nocursor
fi
EOF

# Helper command to launch Windows .exe apps
mkdir -p config/includes.chroot/usr/local/bin
cat << 'EOF' > config/includes.chroot/usr/local/bin/lunaria-run-exe
#!/usr/bin/env bash
if [ $# -eq 0 ]; then
  echo "Usage: lunaria-run-exe /path/to/program.exe"
  exit 1
fi
exec wine "$@"
EOF
chmod +x config/includes.chroot/usr/local/bin/lunaria-run-exe

lb build

mv live-image-amd64.hybrid.iso ../lunariaglass-wine-amd64.iso
echo "ISO successfully built at build/lunariaglass-wine-amd64.iso"
