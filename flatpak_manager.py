#!/usr/bin/env python3
import subprocess
import sys
import shutil

# ANSI Color Codes
RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
GRAY = "\033[90m"

# Define manageable permissions and their flatpak override flags
PERMISSIONS = [
    {
        "id": "filesystem_host",
        "name": "Host Filesystem Access",
        "enable_flag": "--filesystem=host",
        "disable_flag": "--nofilesystem=host",
        "check_str": "filesystems=",
        "check_sub": "host"
    },
    {
        "id": "filesystem_home",
        "name": "Full Home Directory Access",
        "enable_flag": "--filesystem=home",
        "disable_flag": "--nofilesystem=home",
        "check_str": "filesystems=",
        "check_sub": "home"
    },
    {
        "id": "device_all",
        "name": "All Devices / Hardware Access",
        "enable_flag": "--device=all",
        "disable_flag": "--nodevice=all",
        "check_str": "devices=",
        "check_sub": "all"
    },
    {
        "id": "device_dri",
        "name": "GPU / DRI Acceleration Access",
        "enable_flag": "--device=dri",
        "disable_flag": "--nodevice=dri",
        "check_str": "devices=",
        "check_sub": "dri"
    },
    {
        "id": "socket_x11",
        "name": "X11 Window Server Access",
        "enable_flag": "--socket=x11",
        "disable_flag": "--nosocket=x11",
        "check_str": "sockets=",
        "check_sub": "x11"
    },
    {
        "id": "socket_wayland",
        "name": "Wayland Display Server Access",
        "enable_flag": "--socket=wayland",
        "disable_flag": "--nosocket=wayland",
        "check_str": "sockets=",
        "check_sub": "wayland"
    },
    {
        "id": "socket_pulseaudio",
        "name": "PulseAudio / Sound Access",
        "enable_flag": "--socket=pulseaudio",
        "disable_flag": "--nosocket=pulseaudio",
        "check_str": "sockets=",
        "check_sub": "pulseaudio"
    },
    {
        "id": "socket_network",
        "name": "Network Access",
        "enable_flag": "--socket=network",
        "disable_flag": "--nosocket=network",
        "check_str": "sockets=",
        "check_sub": "network"
    },
    {
        "id": "socket_session_bus",
        "name": "Session Bus Access",
        "enable_flag": "--socket=session-bus",
        "disable_flag": "--nosocket=session-bus",
        "check_str": "sockets=",
        "check_sub": "session-bus"
    },
    {
        "id": "talk_name_secrets",
        "name": "Secret Service / Keyring API Access",
        "enable_flag": "--talk-name=org.freedesktop.secrets",
        "disable_flag": "--no-talk-name=org.freedesktop.secrets",
        "check_str": "org.freedesktop.secrets=",
        "check_sub": "talk"
    }
]

def run_cmd(cmd):
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return result.returncode, result.stdout.strip(), result.stderr.strip()

def check_flatpak():
    if not shutil.which("flatpak"):
        print(f"{RED}Error: 'flatpak' command not found. Please install Flatpak first.{RESET}", file=sys.stderr)
        sys.exit(1)

def get_installed_apps():
    code, out, err = run_cmd(["flatpak", "list", "--app", "--columns=application,name"])
    if code != 0:
        print(f"{RED}Error listing flatpaks: {err}{RESET}", file=sys.stderr)
        return []
    
    apps = []
    for line in out.splitlines():
        parts = line.split("\t", 1)
        if len(parts) == 2:
            app_id, name = parts
            apps.append({"app_id": app_id.strip(), "name": name.strip()})
        elif len(parts) == 1 and parts[0].strip():
            apps.append({"app_id": parts[0].strip(), "name": "Unknown"})
    return sorted(apps, key=lambda x: x["name"].lower())

def get_app_overrides(app_id):
    code, out, err = run_cmd(["flatpak", "override", "--user", "--show", app_id])
    if code != 0:
        return ""
    return out

def check_permission_status(override_output, perm):
    for line in override_output.splitlines():
        line_str = line.strip()
        if perm["check_str"] in line_str and perm["check_sub"] in line_str:
            # Check for negative prefixes like nosockets=, nofilesystem=, nodevice=, notalk-name=, etc.
            # Also check for Flatpak negation syntax like '!' before the sub (e.g. sockets=!session-bus)
            # or '=none' for session bus policies
            if line_str.startswith("no") or "!" + perm["check_sub"] in line_str or "=none" in line_str:
                return False
            return True
    return False

def toggle_permission(app_id, perm, enable):
    flag = perm["enable_flag"] if enable else perm["disable_flag"]
    cmd = ["flatpak", "override", "--user", flag, app_id]
    
    action_name = "Enabling" if enable else "Disabling"
    print(f"{YELLOW}{action_name} {perm['name']} for {app_id}...{RESET}")
    
    code, out, err = run_cmd(cmd)
    if code != 0:
        print(f"{RED}Failed to update override: {err}{RESET}")
        return False
    print(f"{GREEN}Successfully updated permissions!{RESET}")
    return True

def app_detail_menu(app):
    while True:
        override_out = get_app_overrides(app["app_id"])
        
        print("\n" + "=" * 60)
        print(f"{CYAN}{BOLD}App: {app['name']}{RESET} {GRAY}({app['app_id']}){RESET}")
        print("=" * 60)
        print(f"{BOLD}Current User Overrides & Permissions:{RESET}\n")
        
        perm_states = []
        for i, perm in enumerate(PERMISSIONS, 1):
            is_enabled = check_permission_status(override_out, perm)
            status_str = f"{GREEN}[ENABLED]{RESET}" if is_enabled else f"{RED}[disabled]{RESET}"
            perm_states.append((perm, is_enabled))
            print(f" {i:2d}. {perm['name'].ljust(35)} {status_str}")
        
        print("\n 0. Back to app list")
        print("-" * 60)
        
        choice = input(f"{YELLOW}Select permission number to toggle (or 0 to go back): {RESET}").strip()
        
        if choice == "0":
            break
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(PERMISSIONS):
                selected_perm, current_status = perm_states[idx]
                new_status = not current_status
                toggle_permission(app["app_id"], selected_perm, new_status)
                input(f"\n{CYAN}Press Enter to continue...{RESET}")
            else:
                print(f"{RED}Invalid selection. Please try again.{RESET}")
        except ValueError:
            print(f"{RED}Please enter a valid number.{RESET}")

def main():
    check_flatpak()
    
    while True:
        print(f"\n{CYAN}Fetching installed Flatpak applications...{RESET}")
        apps = get_installed_apps()
        if not apps:
            print(f"{RED}No installed Flatpak applications found.{RESET}")
            break

        print("\n" + "=" * 60)
        print(f"{CYAN}{BOLD}          Flatpak Permission Manager          {RESET}")
        print("=" * 60)
        
        for i, app in enumerate(apps, 1):
            print(f"{i:3d}. {app['name']} {GRAY}({app['app_id']}){RESET}")
        
        print("\n 0. Exit")
        print("-" * 60)
        choice = input(f"{YELLOW}Select an app number to inspect/modify permissions (or 0 to exit): {RESET}").strip()
        
        if choice == "0" or choice.lower() in ("q", "quit", "exit"):
            print(f"{CYAN}Goodbye!{RESET}")
            break
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(apps):
                app_detail_menu(apps[idx])
            else:
                print(f"{RED}Invalid selection. Please try again.{RESET}")
        except ValueError:
            print(f"{RED}Please enter a valid number.{RESET}")

if __name__ == "__main__":
    main()
