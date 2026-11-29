# Flatpak Permission Manager

An interactive, color-coded Python script to inspect and manage user overrides (such as host filesystem access, home directory, device/GPU acceleration, display sockets, and network permissions) for your installed Flatpak applications.

### Why it's useful for Steam Frame & VR Headsets

When running Flatpaks as independent windows in VR on Linux-based headsets like the **Steam Frame**, apps often encounter permission restrictions that differ from standard desktop mode:

- **File Sharing & Transfers:** Apps like **Discord** or **LocalSend** may fail to send or access files because they lack proper filesystem permissions or portal access in the VR environment.
- **Credentials & Login Persistence:** Browsers and secure apps like **Vivaldi** might fail with errors like *"could not unlock your secure key store"* due to missing D-Bus session bus or secret service permissions.

This tool lets you quickly identify and toggle these overrides per app to ensure they behave correctly in VR.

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
  - Session Bus Access (`--socket=session-bus`)
  - Secret Service / Keyring API Access (`--talk-name=org.freedesktop.secrets`)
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
