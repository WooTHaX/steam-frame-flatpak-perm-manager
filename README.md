# Flatpak Permission Manager

An interactive, color-coded Python script to inspect and manage user overrides (such as host filesystem access, home directory, device/GPU acceleration, display sockets, and network permissions) for your installed Flatpak applications.

## Features

- **App-Centric Inspector:** Select any installed Flatpak app to view its current permission state.
- **Comprehensive Permissions:** Manages:
  - Host Filesystem Access (`--filesystem=host`)
  - Home Directory Access (`--filesystem=home`)
  - All Devices / Hardware (`--device=all`)
  - GPU / DRI Acceleration (`--device=dri`)
  - X11 & Wayland Display Server Sockets
  - Audio (PulseAudio) Access
  - Network Access
- **Color-Coded Status:** Clear green `[ENABLED]` and red `[disabled]` status indicators.
- **Interactive Toggling:** Instantly toggle any permission on or off via `flatpak override --user`.

## Requirements

- Python 3
- `flatpak` installed on your system

## Usage

Run the script interactively:

```bash
python3 flatpak_manager.py
```
