# LunariaGlass OS (Ubuntu 24.04 Noble + Wine Edition)

Builds a bootable 64-bit Live `.iso` on GitHub Actions using **Ubuntu 24.04 (`noble`) + Openbox + Wine** with the **LunariaGlass OS** shell auto-starting at boot.

## Files Included
- `.github/workflows/build-iso.yml` — GitHub Actions workflow that builds `build/lunariaglass-wine-amd64.iso` and uploads it as `LunariaGlassOS-Wine-amd64`.
- `scripts/build-iso.sh` — Configures and builds the `noble` live ISO with Wine, Xorg/Openbox, and the LunariaGlass UI.
- `os-shell/lunaria_shell.py` — Boot animation, account setup wizard, live-clock lock screen with smooth slide-up transition, Spotify widget, and Windows `.exe` / Discord launcher.
