"""Exercise Sloth and McBopomofo on a dedicated X11 VM with both IMs enabled."""
import argparse
import ctypes as c
import os
from pathlib import Path
import shlex
import signal
import subprocess
import time

os.environ["GTK_IM_MODULE"] = "fcitx"
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

x11 = c.CDLL("libX11.so.6")
xtest = c.CDLL("libXtst.so.6")
x11.XOpenDisplay.restype = c.c_void_p
display = c.c_void_p(x11.XOpenDisplay(None))
if not display:
    raise RuntimeError("Run in the VM's X11 session")


def remote(*args):
    return subprocess.check_output(["fcitx5-remote", *args], text=True).strip()


def wait(seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(0.005)


def event(name, pressed):
    if not window.is_active() or not entry.is_focus():
        raise RuntimeError("Test entry lost focus")
    code = x11.XKeysymToKeycode(display, x11.XStringToKeysym(name.encode()))
    if not code or not xtest.XTestFakeKeyEvent(display, code, pressed, 0):
        raise RuntimeError(name)
    x11.XFlush(display)
    wait(0.06)


def check(keys, expected):
    entry.set_text("")
    for key in keys.split():
        if key.startswith("Shift+"):
            event("Shift_L", True)
        event(key.split("+")[-1], True)
        event(key.split("+")[-1], False)
        if key.startswith("Shift+"):
            event("Shift_L", False)
    wait(0.5)
    actual = entry.get_text()
    if actual != expected:
        raise RuntimeError(f"{keys}: expected {expected!r}, got {actual!r}")
    print(keys, actual)


def flatpak_owner():
    owner = subprocess.check_output([
        "busctl", "--user", "call", "org.freedesktop.DBus", "/org/freedesktop/DBus",
        "org.freedesktop.DBus", "GetConnectionUnixProcessID", "s", "org.fcitx.Fcitx5"
    ], text=True).split()[1]
    proc = Path("/proc") / owner
    if os.readlink(proc / "exe") != "/app/bin/fcitx5-bin":
        raise RuntimeError("The desktop input service is not Flatpak Fcitx5")
    info = (proc / "root/.flatpak-info").read_text()
    mounted = "org.fcitx.Fcitx5.Addon.Sloth=" in info
    if mounted == args.removed:
        raise RuntimeError("Unexpected Sloth extension state")
    if args.runtime and f"runtime=runtime/org.kde.Platform/x86_64/{args.runtime}\n" not in info:
        raise RuntimeError("Unexpected KDE runtime")
    print(next(line for line in info.splitlines() if line.startswith("runtime=")))
    print("Flatpak Fcitx5 D-Bus owner", owner)
    return proc


def check_tray():
    value = subprocess.check_output([
        "busctl", "--user", "get-property", "org.x.StatusNotifierWatcher",
        "/org/x/StatusIcon/Icon", "org.x.StatusIcon", "IconName"
    ], text=True)
    icon = Path(shlex.split(value)[1])
    source = owner / "root/app/addons/Sloth/share/icons/hicolor/48x48/apps/fcitx-sloth.png"
    if not icon.is_absolute() or icon.read_bytes() != source.read_bytes():
        raise RuntimeError(f"Unexpected tray icon: {icon}")
    print("Host tray icon matches bundled PNG", icon)


def decoder():
    pid = subprocess.check_output(["pgrep", "-x", "slothd_slothe"], text=True).strip()
    proc = Path("/proc") / pid
    if os.readlink(proc / "exe") != "/app/addons/Sloth/lib/sloth-ime/slothd_slothe":
        raise RuntimeError("Expected one sandboxed Sloth decoder")
    if not (proc / "root/.flatpak-info").is_file():
        raise RuntimeError("Missing sandbox metadata")
    if not (proc / "ns/mnt").samefile(owner / "ns/mnt"):
        raise RuntimeError("Decoder and Fcitx5 do not share a sandbox")
    return pid


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--runtime", help="Expected KDE Platform branch")
parser.add_argument("--tray", action="store_true", help="Check the Cinnamon tray PNG")
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--removed", action="store_true", help="Check McBopomofo after uninstall")
mode.add_argument("--restart", action="store_true",
                    help="Simulate a crash of the sandboxed Sloth decoder")
args = parser.parse_args()
owner = flatpak_owner()
window = Gtk.Window(title="Sloth Flatpak test")
entry = Gtk.Entry()
window.add(entry)
window.show_all()
window.present()
window.get_window().focus(0)
entry.grab_focus()
try:
    wait(0.8)
    if args.removed:
        remote("-s", "mcbopomofo")
        wait(0.7)
        if remote("-n") != "mcbopomofo" or subprocess.run(
                ["pgrep", "-x", "slothd_slothe"], stdout=subprocess.DEVNULL).returncode != 1:
            raise RuntimeError("McBopomofo unavailable or decoder still running")
        check("s u 3 c l 3 Return", "你好")
        raise SystemExit(0)
    for method in ("sloth", "mcbopomofo", "sloth"):
        remote("-s", method)
        wait(0.7)
        if remote("-n") != method:
            raise RuntimeError(f"Cannot select {method}")
        print(method)
        if method == "sloth":
            check("s u 3 c l 3 Return", "你好")
    if args.tray:
        check_tray()
    pid = decoder()
    check("5 k 4 Down Return Return", "這")
    check("s u 3 c l 3 Return Shift+1", "你好！")
    if decoder() != pid:
        raise RuntimeError("Decoder restarted unexpectedly")
    if args.restart:
        os.kill(int(pid), signal.SIGKILL)
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            wait(0.2)
            try:
                if decoder() != pid:
                    break
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        else:
            raise RuntimeError("Decoder did not recover")
        wait(0.7)
        print("decoder recovered", pid, "->", decoder())
        check("s u 3 c l 3 Return", "你好")
        check("s u 3 c l 3 Return Shift+1", "你好！")
finally:
    window.destroy()
    x11.XCloseDisplay(display)
