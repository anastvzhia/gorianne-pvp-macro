"""
Gorianne's PvP Macro - a fast, clean macro app for Blox Fruits.
Dependencies: customtkinter, pynput, keyboard, pillow
Build: python -m PyInstaller --noconsole --onefile --uac-admin --icon=icon.ico --add-data "icon.ico;." --name "Gorianne's PvP Macro" macro_hub.py
"""
import copy
import ctypes
import json
import os
import random
import sys
import threading
import time
from datetime import datetime
from tkinter import filedialog

# ============================================================
# DEPENDENCY BOOTSTRAP
# Source runs install missing packages automatically. A PyInstaller
# exe is frozen and already contains everything, so this is a no-op there.
# ============================================================
_REQUIRED_PACKAGES = [
    ("customtkinter", "customtkinter"),
    ("pynput", "pynput"),
    ("keyboard", "keyboard"),
    ("PIL", "pillow"),
    ("mss", "mss"),
    ("rapidocr_onnxruntime", "rapidocr-onnxruntime"),
]


def _bootstrap_dependencies():
    if getattr(sys, "frozen", False):
        return
    import importlib.util
    import subprocess
    missing = [pip_name for mod, pip_name in _REQUIRED_PACKAGES
               if importlib.util.find_spec(mod) is None]
    if not missing:
        return
    print("Installing missing dependencies:", ", ".join(missing))
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", *missing], check=False)
    except Exception as exc:
        print("Dependency install failed:", exc)


_bootstrap_dependencies()

import customtkinter as ctk
import keyboard as kb
import tkinter as tk
from pynput import mouse as pm

# ============================================================
# THEME  (black / red)
# ============================================================
APP_NAME = "Gorianne's PvP Macro"
APP_SIZE = "1240x820"
CONFIG_FILE = "macros.json"
ICON_FILE = "icon.ico"
THEME_MODE = "dark"

BG = "#111113"
PANEL = "#18181C"
PANEL_ALT = "#202026"
PANEL_SOFT = "#282830"
BORDER = "#34343E"
TEXT = "#EFEAE4"
MUTED = "#9E9893"
ACCENT = "#9E1B24"
HOVER = "#B8232E"
ACCENT_DARK = "#3A1218"
ACCENT_ACTIVE = "#F3ECE4"
SUCCESS = "#38B778"
WARN = "#D9822B"
DANGER = "#E03E4B"

FONT = ("Segoe UI", 12)
FONT_BOLD = ("Segoe UI", 12, "bold")
FONT_SMALL = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 22, "bold")
FONT_MONO = ("Consolas", 10)

BUILD_COMMAND = ('python -m PyInstaller --noconsole --onefile --uac-admin --icon=icon.ico '
                 '--add-data "icon.ico;." --name "Gorianne\'s PvP Macro" macro_hub.py')

TEMPLATES = {
    "Flash Tap (3 > Z)": [
        {"key": "3", "hold_ms": 0, "delay_after_ms": 60, "jitter_ms": 0},
        {"key": "z", "hold_ms": 0, "delay_after_ms": 0, "jitter_ms": 0},
    ],
    "Quick Combo (Z > X)": [
        {"key": "z", "hold_ms": 0, "delay_after_ms": 80, "jitter_ms": 0},
        {"key": "x", "hold_ms": 0, "delay_after_ms": 0, "jitter_ms": 0},
    ],
    "Blox Fruits Burst (3 > Z > X > 2)": [
        {"key": "3", "hold_ms": 0, "delay_after_ms": 70, "jitter_ms": 0},
        {"key": "z", "hold_ms": 0, "delay_after_ms": 90, "jitter_ms": 0},
        {"key": "x", "hold_ms": 0, "delay_after_ms": 70, "jitter_ms": 0},
        {"key": "2", "hold_ms": 0, "delay_after_ms": 0, "jitter_ms": 0},
    ],
    "Fruit -> Skill -> M1": [
        {"key": "1", "hold_ms": 0, "delay_after_ms": 70, "jitter_ms": 0},
        {"key": "z", "hold_ms": 0, "delay_after_ms": 90, "jitter_ms": 0},
        {"key": "x", "hold_ms": 0, "delay_after_ms": 0, "jitter_ms": 0},
    ],
    "Air Soru Spam": [
        {"key": "space", "hold_ms": 0, "delay_after_ms": 35, "jitter_ms": 0},
        {"key": "q", "hold_ms": 0, "delay_after_ms": 35, "jitter_ms": 0},
    ],
}

# ============================================================
# UTILITIES
# ============================================================
def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resource_path(name):
    base = getattr(sys, "_MEIPASS", app_dir())
    p = os.path.join(base, name)
    if os.path.exists(p):
        return p
    return os.path.join(app_dir(), name)


_CONFIG_DIR = None


def _dir_writable(path):
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".write_probe")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("x")
        os.remove(probe)
        return True
    except Exception:
        return False


def config_dir():
    """Portable next to the exe when possible, otherwise %APPDATA%."""
    global _CONFIG_DIR
    if _CONFIG_DIR is None:
        base = app_dir()
        if _dir_writable(base):
            _CONFIG_DIR = base
        else:
            fallback = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                                    "GoriannePvPMacro")
            os.makedirs(fallback, exist_ok=True)
            _CONFIG_DIR = fallback
    return _CONFIG_DIR


def config_path():
    return os.path.join(config_dir(), CONFIG_FILE)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def safe_int(v, default=0):
    try:
        return int(float(v))
    except Exception:
        return default


def is_admin():
    if sys.platform != "win32":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def is_roblox_foreground():
    """True when Roblox is focused (or when the check is unavailable)."""
    if sys.platform != "win32":
        return True
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False
        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = (buf.value or "").lower()
        if "roblox" in title:
            return True

        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value:
            kernel32 = ctypes.windll.kernel32
            hproc = kernel32.OpenProcess(0x1000, False, pid.value)
            if hproc:
                try:
                    size = ctypes.c_ulong(260)
                    exe_buf = ctypes.create_unicode_buffer(260)
                    if kernel32.QueryFullProcessImageNameW(hproc, 0, exe_buf, ctypes.byref(size)):
                        exe = (exe_buf.value or "").lower()
                        if "roblox" in exe:
                            return True
                finally:
                    kernel32.CloseHandle(hproc)
        return False
    except Exception:
        return True


# ============================================================
# KEY NORMALIZATION
# ============================================================
MOUSE_BTN_MAP = {
    "mouse:left": pm.Button.left,
    "mouse:right": pm.Button.right,
    "mouse:middle": pm.Button.middle,
    "mouse:x1": pm.Button.x1,
    "mouse:x2": pm.Button.x2,
}
PM_TO_NAME = {v: k for k, v in MOUSE_BTN_MAP.items()}

KEY_ALIASES = {
    "control": "ctrl", "ctrl_l": "left ctrl", "ctrl_r": "right ctrl",
    "lctrl": "left ctrl", "rctrl": "right ctrl",
    "control_l": "left ctrl", "control_r": "right ctrl",
    "alt_l": "left alt", "alt_r": "right alt", "lalt": "left alt", "ralt": "right alt",
    "alt_gr": "right alt", "altgr": "right alt",
    "shift_l": "left shift", "shift_r": "right shift", "lshift": "left shift", "rshift": "right shift",
    "esc": "esc", "escape": "esc",
    "return": "enter", "enter": "enter",
    "spacebar": "space", " ": "space",
    "capslock": "caps lock", "caps_lock": "caps lock",
    "numlock": "num lock", "num_lock": "num lock",
    "scrolllock": "scroll lock", "scroll_lock": "scroll lock",
    "printscreen": "print screen", "print_screen": "print screen", "prtsc": "print screen",
    "arrow_up": "up", "arrow_down": "down", "arrow_left": "left", "arrow_right": "right",
    "windows": "left windows", "win": "left windows", "cmd": "left windows",
    "pgup": "page up", "pgdn": "page down",
    "del": "delete", "ins": "insert",
}


def norm_key(name):
    n = str(name).strip().lower()
    if not n:
        return ""
    if n.startswith("mouse:"):
        btn = n.split(":", 1)[1].strip()
        btn = {"button9": "x1", "button8": "x2", "xbutton1": "x1", "xbutton2": "x2"}.get(btn, btn)
        return "mouse:" + btn
    if n.startswith("mouse "):
        btn = n.split(" ", 1)[1].strip()
        btn = {"button9": "x1", "button8": "x2", "xbutton1": "x1", "xbutton2": "x2"}.get(btn, btn)
        return "mouse:" + btn
    n = KEY_ALIASES.get(n, n)
    if n.startswith("f") and n[1:].isdigit():
        return "f" + str(int(n[1:]))
    return n


def is_mk(key):
    return str(key).lower().startswith("mouse:")


def key_disp(k):
    s = str(k)
    if s.lower().startswith("mouse:"):
        return "MOUSE " + s.split(":", 1)[1].upper()
    return s.upper()


# ============================================================
# CONFIG
# ============================================================
def default_cfg():
    return {
        "active_profile": "Default",
        "settings": {
            "delay_multiplier": 1.0,
            "auto_pause_chat": True,
            "roblox_only": True,
            "post_run_cooldown_ms": 120,
            "trigger_debounce_ms": 60,
            "min_tap_hold_ms": 1,
            "instant_burst": True,
            "smooth_transitions": True,
            "stuck_key_timeout_s": 20,
            "always_on_top": False,
            "preset_favorites": [],
            "preset_recents": [],
            "bounty_ocr_enabled": False,
            "bounty_region": None,
            "bounty_confidence": 0.6,
            "bounty_poll_ms": 3000,
            "bounty_mode": "Manual",
        },
        "profiles": {
            "Default": {
                "macros": [
                    {
                        "name": "Flash Tap",
                        "enabled": True,
                        "trigger": {"type": "keyboard", "key": "r"},
                        "suppress": False,
                        "mode": "Run Once",
                        "steps": [
                            {"key": "r", "hold_ms": 0, "delay_after_ms": 60, "jitter_ms": 0},
                            {"key": "1", "hold_ms": 0, "delay_after_ms": 60, "jitter_ms": 0},
                            {"key": "z", "hold_ms": 0, "delay_after_ms": 0, "jitter_ms": 0},
                        ],
                    },
                    {
                        "name": "Air Soru Spam",
                        "enabled": True,
                        "trigger": {"type": "keyboard", "key": "r"},
                        "suppress": False,
                        "mode": "Hold to Repeat",
                        "steps": [
                            {"key": "space", "hold_ms": 0, "delay_after_ms": 35, "jitter_ms": 0},
                            {"key": "q", "hold_ms": 0, "delay_after_ms": 35, "jitter_ms": 0},
                        ],
                    },
                    {
                        "name": "Custom Combo Link",
                        "enabled": True,
                        "trigger": {"type": "keyboard", "key": "f6"},
                        "suppress": False,
                        "mode": "Run Once",
                        "steps": [
                            {"key": "1", "hold_ms": 0, "delay_after_ms": 100, "jitter_ms": 0},
                            {"key": "e", "hold_ms": 0, "delay_after_ms": 120, "jitter_ms": 0},
                            {"key": "2", "hold_ms": 0, "delay_after_ms": 100, "jitter_ms": 0},
                            {"key": "z", "hold_ms": 300, "delay_after_ms": 0, "jitter_ms": 0},
                        ],
                    },
                ]
            }
        },
    }


class ConfigManager:
    def __init__(self, path):
        self.path = path
        self.data = default_cfg()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self.data = self._merge(default_cfg(), json.load(f))
            except Exception:
                self.data = default_cfg()
                self.save()
        else:
            self.data = default_cfg()
            self.save()
        self._ensure()
        return self.data

    def save(self):
        self._ensure()
        path = self.path
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        except Exception:
            pass
        # Atomic write: a crash mid-save must never corrupt macros.json.
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as src, \
                        open(path + ".bak", "w", encoding="utf-8") as dst:
                    dst.write(src.read())
            except Exception:
                pass
        os.replace(tmp, path)

    def _merge(self, base, loaded):
        if not isinstance(loaded, dict):
            return base
        out = copy.deepcopy(base)
        for k, v in loaded.items():
            if isinstance(v, dict) and isinstance(out.get(k), dict):
                out[k] = self._merge(out[k], v)
            else:
                out[k] = v
        return out

    def _ensure(self):
        d = self.data
        if not isinstance(d.get("profiles"), dict) or not d["profiles"]:
            d["profiles"] = default_cfg()["profiles"]
        if d.get("active_profile") not in d["profiles"]:
            d["active_profile"] = next(iter(d["profiles"].keys()))
        s = d.setdefault("settings", {})
        s.setdefault("delay_multiplier", 1.0)
        s.setdefault("auto_pause_chat", True)
        s.setdefault("roblox_only", True)
        s.setdefault("post_run_cooldown_ms", 120)
        s.setdefault("trigger_debounce_ms", 60)
        s.setdefault("min_tap_hold_ms", 1)
        s.setdefault("instant_burst", True)
        s.setdefault("smooth_transitions", True)
        s.setdefault("stuck_key_timeout_s", 20)
        s.setdefault("always_on_top", False)
        if not isinstance(s.get("preset_favorites"), list): s["preset_favorites"] = []
        if not isinstance(s.get("preset_recents"), list): s["preset_recents"] = []
        s["stuck_key_timeout_s"] = clamp(safe_int(s.get("stuck_key_timeout_s"), 20), 3, 600)
        s["always_on_top"] = bool(s.get("always_on_top", False))
        d.setdefault("user_presets", [])
        if not isinstance(d["user_presets"], list):
            d["user_presets"] = []
        s.setdefault("bounty_ocr_enabled", False)
        s.setdefault("bounty_region", None)
        s.setdefault("bounty_confidence", 0.6)
        s.setdefault("bounty_poll_ms", 3000)
        s.setdefault("bounty_mode", "Manual")
        s.setdefault("window_geometry", None)
        try:
            s["delay_multiplier"] = clamp(float(s["delay_multiplier"]), 0.5, 2.0)
        except Exception:
            s["delay_multiplier"] = 1.0
        try:
            s["bounty_confidence"] = clamp(float(s["bounty_confidence"]), 0.0, 1.0)
        except Exception:
            s["bounty_confidence"] = 0.6
        s["post_run_cooldown_ms"] = clamp(safe_int(s.get("post_run_cooldown_ms"), 120), 0, 5000)
        s["trigger_debounce_ms"] = clamp(safe_int(s.get("trigger_debounce_ms"), 60), 0, 1000)
        s["smooth_transitions"] = bool(s.get("smooth_transitions", True))
        s["min_tap_hold_ms"] = clamp(safe_int(s.get("min_tap_hold_ms"), 1), 0, 200)
        s["instant_burst"] = bool(s.get("instant_burst", True))
        s["bounty_poll_ms"] = clamp(safe_int(s.get("bounty_poll_ms"), 3000), 1000, 60000)
        if s["bounty_mode"] not in ("Manual", "Post-combo", "Interval"):
            s["bounty_mode"] = "Manual"
        r = s.get("bounty_region")
        if r is not None:
            if not (isinstance(r, list) and len(r) == 4):
                s["bounty_region"] = None
            else:
                s["bounty_region"] = [int(x) for x in r]
        for prof in d["profiles"].values():
            prof.setdefault("macros", [])
            prof["macros"] = [self._norm_macro(m) for m in prof.get("macros", [])]

    def _norm_macro(self, m):
        m = copy.deepcopy(m) if isinstance(m, dict) else {}
        m.setdefault("name", "New Macro")
        m.setdefault("enabled", True)
        t = m.get("trigger") if isinstance(m.get("trigger"), dict) else {}
        t.setdefault("type", "keyboard")
        t.setdefault("key", "r")
        m["trigger"] = t
        m.setdefault("suppress", False)
        m.setdefault("mode", "Run Once")
        if m["mode"] not in ("Run Once", "Hold to Repeat", "Toggle Loop"):
            m["mode"] = "Run Once"
        steps = []
        for st in (m.get("steps") or []):
            if isinstance(st, dict):
                step = {
                    "key": norm_key(st.get("key", "a")),
                    "hold_ms": max(0, safe_int(st.get("hold_ms", 0))),
                    "delay_after_ms": max(0, safe_int(st.get("delay_after_ms", 0))),
                    "jitter_ms": max(0, safe_int(st.get("jitter_ms", 0))),
                }
                # Preserve editor hints / manual-pause labels. Older configs
                # simply do not have this key.
                if st.get("note"):
                    step["note"] = str(st["note"])
                steps.append(step)
        m["steps"] = steps
        return m


# ============================================================
# LOW-LEVEL INPUT (SendInput on Windows, fallback to libraries)
# ============================================================
VK_MAP = {
    "left ctrl": 0xA2, "right ctrl": 0xA3, "ctrl": 0x11,
    "left shift": 0xA0, "right shift": 0xA1, "shift": 0x10,
    "left alt": 0xA4, "right alt": 0xA5, "alt": 0x12,
    "enter": 0x0D, "esc": 0x1B, "tab": 0x09, "space": 0x20,
    "backspace": 0x08, "caps lock": 0x14, "num lock": 0x90, "scroll lock": 0x91,
    "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27,
    "insert": 0x2D, "delete": 0x2E, "home": 0x24, "end": 0x23,
    "page up": 0x21, "page down": 0x22,
    "print screen": 0x2C, "pause": 0x13,
    "left windows": 0x5B, "right windows": 0x5C,
    "left mouse": 0x01, "right mouse": 0x02,
}
EXTENDED_KEYS = {
    "right ctrl", "right alt", "insert", "delete", "home", "end",
    "page up", "page down", "up", "down", "left", "right",
    "left windows", "right windows", "print screen",
}
MOUSE_FLAGS = {
    "mouse:left": (0x0002, 0x0004),
    "mouse:right": (0x0008, 0x0010),
    "mouse:middle": (0x0020, 0x0040),
    "mouse:x1": (0x0080, 0x0100),
    "mouse:x2": (0x0200, 0x0400),
}


class InputController:
    def __init__(self):
        self.mouse = pm.Controller()
        self.held = {}  # key -> time it was pressed down
        self.lock = threading.Lock()
        self.user32 = None
        self._inputs = None
        if sys.platform == "win32":
            try:
                self._build_structs()
                self.user32 = ctypes.windll.user32
            except Exception:
                self.user32 = None

    def _build_structs(self):
        PUL = ctypes.POINTER(ctypes.c_ulong)

        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort),
                        ("dwFlags", ctypes.c_ulong), ("time", ctypes.c_ulong),
                        ("dwExtraInfo", PUL)]

        class MOUSEINPUT(ctypes.Structure):
            _fields_ = [("dx", ctypes.c_long), ("dy", ctypes.c_long),
                        ("mouseData", ctypes.c_ulong), ("dwFlags", ctypes.c_ulong),
                        ("time", ctypes.c_ulong), ("dwExtraInfo", PUL)]

        class HARDWAREINPUT(ctypes.Structure):
            _fields_ = [("uMsg", ctypes.c_ulong), ("wParamL", ctypes.c_ushort),
                        ("wParamH", ctypes.c_ushort)]

        class INPUTUNION(ctypes.Union):
            _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]

        class INPUT(ctypes.Structure):
            _fields_ = [("type", ctypes.c_ulong), ("union", INPUTUNION)]

        self._inputs = (KEYBDINPUT, MOUSEINPUT, INPUTUNION, INPUT, PUL)

    def _send_key(self, key, down):
        if self.user32 is None or self._inputs is None:
            return False
        try:
            KEYBDINPUT, _, _, INPUT, PUL = self._inputs
            vk = VK_MAP.get(key)
            if vk is None and len(key) == 1:
                vk = ord(key.upper())
            if vk is None and key.startswith("f") and key[1:].isdigit():
                n = int(key[1:])
                if 1 <= n <= 24:
                    vk = 0x70 + n - 1
            if vk is None:
                return False
            scan = self.user32.MapVirtualKeyW(vk, 0)
            flags = 0x0000  # CSInputs Keyboard.Send: wVk + wScan, no SCANCODE flag
            if key in EXTENDED_KEYS:
                flags |= 0x0001
            if not down:
                flags |= 0x0002
            extra = ctypes.c_ulong(0)
            inp = INPUT()
            inp.type = 1
            inp.union.ki = KEYBDINPUT(vk, scan, flags, 0, ctypes.cast(ctypes.pointer(extra), PUL))
            return self.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp)) == 1
        except Exception:
            return False

    def _send_mouse(self, key, down):
        if self.user32 is None or self._inputs is None:
            return False
        try:
            _, MOUSEINPUT, _, INPUT, PUL = self._inputs
            down_flag, up_flag = MOUSE_FLAGS[key]
            extra = ctypes.c_ulong(0)
            inp = INPUT()
            inp.type = 0
            inp.union.mi = MOUSEINPUT(0, 0, 0, down_flag if down else up_flag, 0,
                                      ctypes.cast(ctypes.pointer(extra), PUL))
            return self.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp)) == 1
        except Exception:
            return False

    def press(self, key):
        key = norm_key(key)
        if not key:
            return
        with self.lock:
            self.held[key] = time.time()
        try:
            if is_mk(key):
                if not self._send_mouse(key, True):
                    btn = MOUSE_BTN_MAP.get(key)
                    if btn:
                        self.mouse.press(btn)
            else:
                if not self._send_key(key, True):
                    kb.press(key)
        except Exception:
            pass

    def release(self, key):
        key = norm_key(key)
        if not key:
            return
        with self.lock:
            self.held.pop(key, None)
        try:
            if is_mk(key):
                if not self._send_mouse(key, False):
                    btn = MOUSE_BTN_MAP.get(key)
                    if btn:
                        self.mouse.release(btn)
            else:
                if not self._send_key(key, False):
                    kb.release(key)
        except Exception:
            pass

    def tap(self, key, hold_ms=0, stop_event=None):
        self.press(key)
        end = time.perf_counter() + max(0, hold_ms) / 1000.0
        while True:
            if stop_event is not None and stop_event.is_set():
                break
            rem = end - time.perf_counter()
            if rem <= 0:
                break
            if rem > 0.006:
                time.sleep(rem - 0.004)
            elif rem > 0.001:
                time.sleep(0.0005)
        self.release(key)

    def burst(self, keys, hold_ms=0, stop_event=None):
        """Press several keys with no wait between downs (near-simultaneous)."""
        keys = [norm_key(k) for k in keys]
        keys = [k for k in keys if k]
        if not keys:
            return
        for k in keys:
            self.press(k)
        end = time.perf_counter() + max(1, hold_ms) / 1000.0
        while True:
            if stop_event is not None and stop_event.is_set():
                break
            rem = end - time.perf_counter()
            if rem <= 0:
                break
            if rem > 0.006:
                time.sleep(rem - 0.004)
            elif rem > 0.001:
                time.sleep(0.0005)
        for k in keys:
            self.release(k)

    def release_all(self):
        with self.lock:
            keys = list(self.held)
            self.held.clear()
        for k in keys:
            try:
                if is_mk(k):
                    if not self._send_mouse(k, False):
                        btn = MOUSE_BTN_MAP.get(k)
                        if btn:
                            self.mouse.release(btn)
                else:
                    if not self._send_key(k, False):
                        kb.release(k)
            except Exception:
                pass


# ============================================================
# RECORDER
# ============================================================
class Recorder:
    def __init__(self):
        self.recording = False
        self.events = []
        self.down_times = {}
        self.lock = threading.Lock()
        self.kb_hook = None
        self.mouse_listener = None
        self.ignore_until = 0.0

    def start(self):
        with self.lock:
            self.events = []
            self.down_times = {}
            self.recording = True
            self.ignore_until = time.perf_counter() + 0.25
        try:
            self.kb_hook = kb.hook(self._on_key, suppress=False)
        except Exception:
            self.kb_hook = None
        try:
            self.mouse_listener = pm.Listener(on_click=self._on_click)
            self.mouse_listener.start()
        except Exception:
            self.mouse_listener = None

    def stop(self):
        self.recording = False
        try:
            if self.kb_hook:
                kb.unhook(self.kb_hook)
        except Exception:
            pass
        self.kb_hook = None
        try:
            if self.mouse_listener:
                self.mouse_listener.stop()
        except Exception:
            pass
        self.mouse_listener = None
        return self._build_steps()

    def _record(self, name, down):
        if not self.recording:
            return
        now = time.perf_counter()
        if now < self.ignore_until:
            return
        with self.lock:
            if down:
                if name in self.down_times:
                    return
                self.down_times[name] = now
            else:
                self.down_times.pop(name, None)
            self.events.append((now, name, down))

    def _on_key(self, event):
        try:
            name = norm_key(getattr(event, "name", ""))
        except Exception:
            return
        if not name or name in ("f10", "f12"):
            return
        et = getattr(event, "event_type", "")
        if et == "down":
            self._record(name, True)
        elif et == "up":
            self._record(name, False)

    def _on_click(self, x, y, button, pressed):
        name = PM_TO_NAME.get(button)
        if name:
            self._record(name, pressed)

    def _build_steps(self):
        with self.lock:
            events = list(self.events)
        ordered = []
        open_press = {}
        for t, name, down in events:
            if down:
                st = {"key": name, "hold_ms": 0, "delay_after_ms": 0, "jitter_ms": 0,
                      "_p": t, "_r": t}
                ordered.append(st)
                open_press.setdefault(name, []).append(st)
            else:
                stack = open_press.get(name)
                if stack:
                    st = stack.pop()
                    st["_r"] = t
                    st["hold_ms"] = max(0, int((t - st["_p"]) * 1000))
        steps = []
        for i, st in enumerate(ordered):
            if i < len(ordered) - 1:
                nxt = ordered[i + 1]
                gap = (nxt["_p"] - st.get("_r", st["_p"])) * 1000
                st["delay_after_ms"] = max(0, int(gap))
            hold = int(st.get("hold_ms", 0))
            st["hold_ms"] = hold if hold >= 30 else 0
            st.pop("_p", None)
            st.pop("_r", None)
            if st.get("key"):
                steps.append(st)
        return steps


# ============================================================
# ENGINE
# ============================================================
class Engine:
    def __init__(self, get_config, log_fn, status_fn, on_complete=None):
        self.get_config = get_config
        self.log = log_fn
        self.set_status = status_fn
        self.on_complete = on_complete
        self.input = InputController()
        self.paused = False
        self.killed = False
        self.lock = threading.RLock()
        self.loops = {}
        self.active = {}
        self.last_fire = {}
        self.held_triggers = set()
        self.running_count = 0
        self.mouse_listener = None
        self.key_hooks = []
        self.hotkeys = []
        self.chat_hook = None
        self.suppress_hooks = []
        self.last_down = {}
        self.watchdog_thread = None

    # ---- lifecycle ----
    def start(self):
        self.killed = False
        self._install_hotkeys()
        self._install_mouse()
        self._install_chat_hook()
        self._install_suppression()
        self._start_watchdog()
        self.log("Engine ready. F10 = pause/resume, F12 = kill switch.")

    def _start_watchdog(self):
        if self.watchdog_thread and self.watchdog_thread.is_alive():
            return

        def loop():
            while not self.killed:
                time.sleep(1.0)
                try:
                    timeout = safe_int(
                        self.get_config().get("settings", {}).get("stuck_key_timeout_s", 20), 20)
                    now = time.time()
                    with self.input.lock:
                        stale = [k for k, t in list(self.input.held.items())
                                 if now - t >= timeout]
                    for key in stale:
                        self.input.release(key)
                        try:
                            self.log(f"Watchdog: releasing stuck key {key_disp(key)}")
                        except Exception:
                            pass
                except Exception:
                    pass

        self.watchdog_thread = threading.Thread(target=loop, daemon=True)
        self.watchdog_thread.start()

    def stop(self):
        self.killed = True
        self.pause(False, False)
        for ev in list(self.loops.values()):
            ev.set()
        self.loops.clear()
        self._remove_hooks()
        self.input.release_all()
        self.log("Engine stopped.")

    def _remove_hooks(self):
        for h in self.hotkeys:
            try:
                kb.remove_hotkey(h)
            except Exception:
                pass
        self.hotkeys.clear()
        for h in self.suppress_hooks:
            try:
                kb.remove_hotkey(h)
            except Exception:
                pass
        self.suppress_hooks.clear()
        for key in self.key_hooks:
            try:
                kb.unhook_key(key)
            except Exception:
                pass
        self.key_hooks.clear()
        try:
            if self.chat_hook:
                kb.unhook(self.chat_hook)
        except Exception:
            pass
        self.chat_hook = None
        try:
            if self.mouse_listener:
                self.mouse_listener.stop()
        except Exception:
            pass
        self.mouse_listener = None

    def reload(self):
        was_paused = self.paused
        self._remove_hooks()
        if not self.killed:
            self._install_hotkeys()
            self._install_mouse()
            self._install_chat_hook()
            self._install_suppression()
        self.paused = was_paused
        self._status()

    def _status(self):
        with self.lock:
            n = self.running_count
            paused = self.paused
        self.set_status("PAUSED" if paused else ("RUNNING" if n > 0 else "ACTIVE"))

    def _change_running(self, delta):
        with self.lock:
            self.running_count = max(0, self.running_count + delta)
        self._status()

    def pause(self, value=None, announce=True):
        with self.lock:
            self.paused = (not self.paused) if value is None else bool(value)
        if self.paused:
            self.input.release_all()
        if announce:
            self.log("Paused." if self.paused else "Resumed.")
        self._status()

    def kill_switch(self):
        for ev in list(self.loops.values()):
            ev.set()
        self.loops.clear()
        self.input.release_all()
        with self.lock:
            self.running_count = 0
        self.held_triggers.clear()
        self.log("Kill switch: all macros stopped, keys released.")
        self._status()

    def watchdog(self):
        self.input.release_all()
        self.log("Watchdog: released all held keys and buttons.")

    # ---- hooks ----
    def _install_hotkeys(self):
        try:
            self.hotkeys.append(kb.add_hotkey("f10", lambda: self.pause(None, True), suppress=False))
            self.hotkeys.append(kb.add_hotkey("f12", lambda: self.kill_switch(), suppress=False))
        except Exception as e:
            self.log(f"Hotkey error: {e}")

        cfg = self.get_config()
        prof = cfg["profiles"].get(cfg.get("active_profile"), {})
        bound = set()
        for m in prof.get("macros", []):
            if not m.get("enabled", True):
                continue
            trig = m.get("trigger", {})
            if trig.get("type") != "keyboard":
                continue
            key = norm_key(trig.get("key", ""))
            if not key or key in ("f10", "f12") or key in bound:
                continue
            bound.add(key)
            try:
                kb.on_press_key(key, lambda e, k=key: self._trigger("keyboard", k, True), suppress=False)
                kb.on_release_key(key, lambda e, k=key: self._trigger("keyboard", k, False), suppress=False)
                self.key_hooks.append(key)
            except Exception as e:
                self.log(f"Could not bind {key}: {e}")

    def _install_suppression(self):
        cfg = self.get_config()
        prof = cfg["profiles"].get(cfg.get("active_profile"), {})
        seen = set()
        for m in prof.get("macros", []):
            if not m.get("enabled", True) or not m.get("suppress", False):
                continue
            t = m.get("trigger", {})
            if t.get("type") != "keyboard":
                continue
            k = norm_key(t.get("key", ""))
            if not k or k in ("f10", "f12") or k in seen:
                continue
            seen.add(k)
            try:
                self.suppress_hooks.append(kb.add_hotkey(k, lambda: None, suppress=True, trigger_on_release=False))
            except Exception as e:
                self.log(f"Suppress unavailable for {k}: {e}")

    def _install_chat_hook(self):
        def on_event(event):
            if getattr(event, "event_type", "") != "down":
                return
            name = norm_key(getattr(event, "name", ""))
            if name in ("/", "enter", "esc") and self.get_config().get("settings", {}).get("auto_pause_chat", True):
                if not self.paused:
                    self.pause(True, True)
                    self.log(f"Auto-paused on chat key: {name}")
        try:
            self.chat_hook = kb.hook(on_event, suppress=False)
        except Exception:
            self.chat_hook = None

    def _install_mouse(self):
        def on_click(x, y, button, pressed):
            name = PM_TO_NAME.get(button)
            if name:
                self._trigger("mouse", name, pressed)
        try:
            self.mouse_listener = pm.Listener(on_click=on_click)
            self.mouse_listener.start()
        except Exception as e:
            self.log(f"Mouse hook error: {e}")

    # ---- trigger dispatch ----
    def _guard_ok(self):
        if not self.get_config().get("settings", {}).get("roblox_only", True):
            return True
        return is_roblox_foreground()

    def _matches(self, trigger_type, key):
        cfg = self.get_config()
        pname = cfg.get("active_profile")
        prof = cfg["profiles"].get(pname, {})
        out = []
        for i, m in enumerate(prof.get("macros", [])):
            if not m.get("enabled", True):
                continue
            t = m.get("trigger", {})
            if t.get("type") != trigger_type:
                continue
            if norm_key(t.get("key", "")) != norm_key(key):
                continue
            out.append((f"{pname}::{i}::{m.get('name','')}", m))
        return out

    def _trigger(self, kind, key, down):
        if self.killed:
            return
        key = norm_key(key)
        tk = (kind, key)
        if down:
            if tk in self.held_triggers:
                return  # ignore OS key-repeat
            debounce = safe_int(self.get_config().get("settings", {}).get("trigger_debounce_ms", 60), 60) / 1000.0
            if debounce > 0:
                now = time.perf_counter()
                if now - self.last_down.get(tk, 0.0) < debounce:
                    return
                self.last_down[tk] = now
            self.held_triggers.add(tk)
        else:
            self.held_triggers.discard(tk)

        for mid, macro in self._matches(kind, key):
            mode = macro.get("mode", "Run Once")
            if mode == "Run Once":
                if down:
                    self._try_once(mid, macro, key)
            elif mode == "Toggle Loop":
                if down:
                    self._toggle_loop(mid, macro)
            elif mode == "Hold to Repeat":
                if down:
                    self._start_hold(mid, macro)
                else:
                    self._stop_hold(mid, macro)

    def _try_once(self, mid, macro, key):
        if not self._guard_ok():
            self.log("Blocked: Roblox is not the active window.")
            return
        cfg = self.get_config().get("settings", {})
        cooldown = safe_int(cfg.get("post_run_cooldown_ms", 120), 120) / 1000.0
        now = time.perf_counter()
        with self.lock:
            th = self.active.get(mid)
            if th is not None and th.is_alive():
                return
            last = self.last_fire.get(mid, 0.0)
            if (now - last) < cooldown:
                return
            self.last_fire[mid] = now
        self.log(f"Trigger: {macro.get('name')} [{key_disp(key)}]")
        self.run_async(macro, mid=mid, force=False)

    def test_fire(self, macro):
        self.log(f"Test fire: {macro.get('name')}")
        self.run_async(macro, mid=f"test::{time.perf_counter()}", force=True)

    # ---- execution ----
    def run_async(self, macro, mid=None, force=False):
        def runner():
            try:
                self._run_once(macro, None, force)
            finally:
                with self.lock:
                    if mid and self.active.get(mid) is threading.current_thread():
                        self.active.pop(mid, None)
                if self.on_complete:
                    try:
                        self.on_complete(macro)
                    except Exception:
                        pass
        t = threading.Thread(target=runner, daemon=True)
        if mid:
            with self.lock:
                self.active[mid] = t
        t.start()
        return t

    def _sleep(self, ms, stop, force=False):
        end = time.perf_counter() + max(0, ms) / 1000.0
        while True:
            if self.killed or (stop is not None and stop.is_set()):
                return False
            if self.paused:
                time.sleep(0.03)
                continue
            if not force and self.get_config().get("settings", {}).get("roblox_only", True) and not is_roblox_foreground():
                return False
            rem = end - time.perf_counter()
            if rem <= 0:
                return True
            if rem > 0.006:
                time.sleep(rem - 0.004)
            elif rem > 0.001:
                time.sleep(0.0005)
        return True

    def _run_once(self, macro, stop=None, force=False):
        steps = macro.get("steps", [])
        if not steps:
            return
        settings = self.get_config().get("settings", {})
        mult = float(settings.get("delay_multiplier", 1.0))
        min_hold = safe_int(settings.get("min_tap_hold_ms", 1), 1)
        burst_on = bool(settings.get("instant_burst", True))
        if not force and settings.get("roblox_only", True) and not is_roblox_foreground():
            self.log("Skipped: Roblox is not active.")
            return
        self._change_running(1)

        def metrics(st):
            key = norm_key(st.get("key", ""))
            hold = max(0, int(float(st.get("hold_ms", 0)) * mult))
            delay = max(0, int(float(st.get("delay_after_ms", 0)) * mult))
            jitter = max(0, safe_int(st.get("jitter_ms", 0)))
            if jitter:
                delay = max(0, delay + random.randint(-jitter, jitter))
            return key, hold, delay, jitter

        try:
            i = 0
            while i < len(steps):
                if self.killed or (stop is not None and stop.is_set()):
                    break
                if not force and settings.get("roblox_only", True) and not is_roblox_foreground():
                    self.log("Stopped: focus left Roblox.")
                    break
                while self.paused and not self.killed and not (stop is not None and stop.is_set()):
                    time.sleep(0.03)

                key, hold, delay, jitter = metrics(steps[i])
                if not key:
                    # Note-only steps (manual prompts, waits) still honour their delay.
                    if delay > 0:
                        self._sleep(delay, stop, force)
                    i += 1
                    continue

                group = [(key, hold)]
                j = i
                # Consecutive zero-gap, zero-jitter steps fire together.
                while delay == 0 and jitter == 0 and j + 1 < len(steps):
                    nkey, nhold, ndelay, njitter = metrics(steps[j + 1])
                    if not nkey:
                        break
                    group.append((nkey, nhold))
                    j += 1
                    delay, jitter = ndelay, njitter

                if burst_on and len(group) > 1:
                    # hold 0 means true zero hold for bursts (TGMacro-like)
                    self.input.burst([k for k, _ in group],
                                     hold_ms=max(h for _, h in group),
                                     stop_event=stop)
                else:
                    for k, h in group:
                        if h <= 0:
                            h = min_hold
                        self.input.tap(k, hold_ms=h, stop_event=stop)

                i = j + 1
                if delay > 0 and not self._sleep(delay, stop, force):
                    break
        finally:
            self._change_running(-1)

    def _toggle_loop(self, mid, macro):
        ev = self.loops.get(mid)
        if ev is not None and not ev.is_set():
            ev.set()
            self.loops.pop(mid, None)
            self.log(f"Loop stopped: {macro.get('name')}")
            return
        if not self._guard_ok():
            self.log("Blocked: Roblox is not the active window.")
            return
        ev = threading.Event()
        self.loops[mid] = ev
        self.log(f"Loop started: {macro.get('name')}")

        def loop():
            self._change_running(1)
            try:
                while not ev.is_set() and not self.killed:
                    if self._guard_ok():
                        self._run_once(macro, ev)
                    else:
                        if not self._sleep(150, ev):
                            break
                        continue
                    if ev.is_set() or self.killed or not self._sleep(25, ev):
                        break
            finally:
                if self.loops.get(mid) is ev:
                    self.loops.pop(mid, None)
                self._change_running(-1)
        threading.Thread(target=loop, daemon=True).start()

    def _start_hold(self, mid, macro):
        with self.lock:
            if mid in self.loops:
                return
            if not self._guard_ok():
                self.log("Blocked: Roblox is not the active window.")
                return
            ev = threading.Event()
            self.loops[mid] = ev
        self.log(f"Hold started: {macro.get('name')}")

        def loop():
            self._change_running(1)
            try:
                while not ev.is_set() and not self.killed:
                    if self._guard_ok():
                        self._run_once(macro, ev)
                    else:
                        if not self._sleep(150, ev):
                            break
                        continue
                    if ev.is_set() or self.killed or not self._sleep(25, ev):
                        break
            finally:
                if self.loops.get(mid) is ev:
                    self.loops.pop(mid, None)
                self._change_running(-1)
        threading.Thread(target=loop, daemon=True).start()

    def _stop_hold(self, mid, macro):
        ev = self.loops.pop(mid, None)
        if ev:
            ev.set()
            self.log(f"Hold stopped: {macro.get('name')}")

    def dry_run(self, macro):
        mult = float(self.get_config().get("settings", {}).get("delay_multiplier", 1.0))
        self.log(f"Dry run: {macro.get('name')}  (x{mult:.2f})")
        total = 0
        for i, st in enumerate(macro.get("steps", []), 1):
            hold = max(0, int(float(st.get("hold_ms", 0)) * mult))
            delay = max(0, int(float(st.get("delay_after_ms", 0)) * mult))
            total += hold + delay
            self.log(f"  {i}. {key_disp(st.get('key'))}  hold {hold}ms  gap {delay}ms  jitter Ãƒâ€šÃ‚Â±{st.get('jitter_ms',0)}ms")
        self.log(f"Approx total: {total}ms")


# ============================================================
# OPTIONAL BOUNTY OCR
# ============================================================
def parse_bounty_delta(text):
    import re
    s = str(text or "")
    m = re.search(r"([+\-])\s*(\d[\d\s]{0,12})", s.replace(",", ""))
    if not m:
        return None, s.strip()
    sign = -1 if m.group(1) == "-" else 1
    digits = "".join(ch for ch in m.group(2) if ch.isdigit())
    if not digits:
        return None, s.strip()
    try:
        return sign * int(digits), s.strip()
    except Exception:
        return None, s.strip()


class BountyOCR:
    def __init__(self, log_fn):
        self.log = log_fn
        self.ready = False
        self.available = False
        self.backend = None
        self.error = None
        self.lock = threading.Lock()
        self.Image = None
        self.ImageGrab = None
        self.mss = None
        self.tesseract = None
        self.rapid = None

    def ensure(self):
        with self.lock:
            if self.ready:
                return self.available, self.backend, self.error
            self.ready = True
            try:
                from PIL import Image, ImageGrab
                self.Image, self.ImageGrab = Image, ImageGrab
            except Exception:
                pass
            try:
                import mss
                self.mss = mss
            except Exception:
                pass
            try:
                import pytesseract
                # The Python module alone is not enough: the Tesseract binary
                # must exist. Without this check the UI says "ready" and then
                # every read silently fails.
                pytesseract.get_tesseract_version()
                self.tesseract = pytesseract
                self.backend = "pytesseract"
                self.available = True
            except Exception:
                self.tesseract = None
            if not self.available:
                try:
                    from rapidocr_onnxruntime import RapidOCR
                    self.rapid = RapidOCR()
                    self.backend = "rapidocr"
                    self.available = True
                except Exception:
                    pass
            if not self.available:
                self.error = ("No OCR engine. Install: pip install rapidocr-onnxruntime mss pillow  "
                              "(recommended, no extra binary)  OR  pip install pytesseract + Tesseract OCR")
            elif self.mss is None and self.ImageGrab is None:
                self.available = False
                self.error = "No screen capture. Install: pip install mss pillow"
            return self.available, self.backend, self.error

    def capture(self, region):
        x1, y1, x2, y2 = [int(v) for v in region]
        left, top = min(x1, x2), min(y1, y2)
        w, h = max(1, abs(x2 - x1)), max(1, abs(y2 - y1))
        if self.mss is not None:
            with self.mss.mss() as sct:
                shot = sct.grab({"left": left, "top": top, "width": w, "height": h})
                if self.Image is not None:
                    return self.Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
                return shot
        if self.ImageGrab is not None:
            return self.ImageGrab.grab(bbox=(left, top, left + w, top + h))
        raise RuntimeError("No screen capture backend")

    def read(self, image):
        if self.tesseract is not None:
            try:
                data = self.tesseract.image_to_data(image, output_type=self.tesseract.Output.DICT)
                words, confs = [], []
                for txt, cf in zip(data.get("text", []), data.get("conf", [])):
                    txt = str(txt).strip()
                    if not txt:
                        continue
                    try:
                        c = float(cf)
                    except Exception:
                        c = -1
                    if c >= 0:
                        confs.append(c / 100.0)
                    words.append(txt)
                if words:
                    return " ".join(words), (sum(confs) / len(confs) if confs else 0.0)
                return (self.tesseract.image_to_string(image) or ""), 0.0
            except Exception:
                return (self.tesseract.image_to_string(image) or ""), 0.0
        if self.rapid is not None:
            try:
                import numpy as np
                arr = np.array(image)
            except Exception:
                arr = image
            result, _ = self.rapid(arr)
            words, confs = [], []
            for item in (result or []):
                if len(item) >= 3:
                    words.append(str(item[1]))
                    try:
                        confs.append(float(item[2]))
                    except Exception:
                        pass
            return " ".join(words), (sum(confs) / len(confs) if confs else 0.0)
        raise RuntimeError("No OCR backend")


# ============================================================
# UI
# ============================================================
# ============================================================
# NEW DASHBOARD UI
# ============================================================
import webbrowser
from tkinter import messagebox

from PIL import Image

from presets_data import PRESETS
from presets_library import (
    ABBREV_BY_CANON, CATEGORIES, DIFFICULTIES, STUN_MAP, STUN_SOURCES, PresetSearch,
    display_input, display_move, display_wait, estimate_duration, highlight_spans,
    macro_duration_ms, parse_steps, split_highlight, steps_to_macro_steps,
)

APP_VERSION = "3.1.0"
ABOUT_TEXT = "Macrohub specalized for Bloxfruit pvp\nMIT lincensed open-source  components"
YOUTUBE_URL = "https://www.youtube.com/@Gorianne"
DISCORD_URL = "https://discord.gg/cDQTRkpeJ"


def set_app_user_model_id():
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Gorianne.PvPMacro.31")
    except Exception:
        pass


class Tooltip:
    """Small delayed tooltip for Tk/CTk widgets."""

    def __init__(self, widget, text, delay=450):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.job = None
        self.tip = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _=None):
        self._cancel()
        self.job = self.widget.after(self.delay, self._show)

    def _cancel(self):
        if self.job:
            try:
                self.widget.after_cancel(self.job)
            except Exception:
                pass
            self.job = None

    def _show(self):
        if self.tip or not self.text:
            return
        try:
            x = self.widget.winfo_rootx() + 12
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
            self.tip = tk.Toplevel(self.widget)
            self.tip.wm_overrideredirect(True)
            self.tip.wm_geometry(f"+{x}+{y}")
            tk.Label(self.tip, text=self.text, justify="left", bg=PANEL_SOFT, fg=TEXT,
                     relief="solid", borderwidth=1, padx=8, pady=5,
                     font=("Segoe UI", 9)).pack()
        except Exception:
            self.tip = None

    def _hide(self, _=None):
        self._cancel()
        if self.tip:
            try:
                self.tip.destroy()
            except Exception:
                pass
            self.tip = None


def crop_square(path, size):
    """Center-crop an image to a square and scale it cleanly (no blur)."""
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    side = min(w, h)
    img = img.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
    return img.resize((size, size), Image.LANCZOS)


class MacroHubApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        try:
            self.withdraw()
        except Exception:
            pass
        ctk.set_appearance_mode(THEME_MODE)
        ctk.set_default_color_theme("dark-blue")
        self.title(APP_NAME)
        self.minsize(980, 620)
        self.configure(fg_color=BG)

        self.cfg_mgr = ConfigManager(config_path())
        self.cfg = self.cfg_mgr.load()
        self.geometry(self._initial_geometry())
        self.sel_macro = None
        self.sel_steps = set()
        self.recorder = Recorder()
        self.recording = False
        self.ocr = BountyOCR(self.log)
        self.bounty_total = 0
        self.last_conf = 0.0
        self.last_text = ""
        self.poll_job = None
        self.scan_busy = False
        self.save_job = None
        self.hook_job = None
        self.undo = []
        self.redo = []
        self.loading = True
        self.capturing = False
        self.cap_hook = None
        self.cap_mouse = None
        self.macro_rows = []
        self.step_rows = []
        self.nav_key = "combos"
        self.sidebar_visible = True
        self._transition_job = None
        self._focus_area = ""
        self._presets_dirty = True
        self._preset_sig = None
        self.trigger_conflicts = set()
        self.step_clipboard = []
        self._dirty = False
        self.bounty_history = []
        self.bounty_gains = 0
        self.bounty_losses = 0
        self._avatar_image = None

        # Presets state (persists while the app is open).
        self.runtime_presets = list(PRESETS)
        self.preset_search_engine = PresetSearch(self.runtime_presets)
        self.preset_query = tk.StringVar(value="")
        self.preset_favorites_only = tk.BooleanVar(value=False)
        self.preset_recents_only = tk.BooleanVar(value=False)
        self.preset_category = None
        self.preset_difficulty = None
        self.preset_no_cam = tk.BooleanVar(value=False)
        self.preset_show_broken = tk.BooleanVar(value=False)
        self.preset_results = []
        self.selected_preset_id = None
        self.stun_sources = {}
        self.preset_chip_widgets = {}
        self.cheat_open = tk.BooleanVar(value=False)

        self._rebuild_runtime_presets()
        self.engine = Engine(lambda: self.cfg, self.log, self.set_status, self._on_complete)
        self._set_icon()
        self._build_shell()
        self._build_views()
        self._refresh_profiles()
        self._refresh_macros()
        # Presets are built lazily on first open, then cached. Building 88
        # cards during startup was the main source of the choppy launch.
        self._load_settings()
        self.loading = False
        self._show_view("combos")
        self.after(10, self._reveal)
        self.after(200, self._startup)

    # ------------------------------------------------------------
    # window / assets
    # ------------------------------------------------------------
    @staticmethod
    def _clamp_geometry(saved, screen_w, screen_h):
        """Returns (w, h, x, y) that always fits on the current screen."""
        import re
        # Leave room for the title bar and taskbar on small laptops.
        max_w = max(980, screen_w - 40)
        max_h = max(620, screen_h - 120)
        w = min(1240, max_w)
        h = min(820, max_h)
        x = (screen_w - w) // 2
        y = max(0, (screen_h - h) // 2)

        if saved:
            m = re.match(r"^(\d+)x(\d+)([+-]\d+)([+-]\d+)$", str(saved))
            if m:
                w = max(980, min(max_w, int(m.group(1))))
                h = max(620, min(max_h, int(m.group(2))))
                x = int(m.group(3))
                y = int(m.group(4))
                x = max(-50, min(x, max(0, screen_w - 200)))
                y = max(0, min(y, max(0, screen_h - 200)))
        return w, h, x, y

    def _initial_geometry(self):
        w, h, x, y = self._clamp_geometry(
            self.cfg.get("settings", {}).get("window_geometry"),
            self.winfo_screenwidth(), self.winfo_screenheight())
        return f"{w}x{h}{x:+d}{y:+d}"

    def _set_icon(self):
        try:
            p = resource_path(ICON_FILE)
            if os.path.exists(p):
                self.iconbitmap(p)
                try:
                    self.iconbitmap(default=p)
                except Exception:
                    pass
        except Exception:
            pass

    def _reveal(self):
        try:
            self.deiconify()
            self.update_idletasks()
        except Exception:
            pass
        enable_dark_titlebar(self)
        if sys.platform == "win32":
            try:
                self.attributes("-alpha", 0.0)
                self._fade(0)
            except Exception:
                pass

    def _fade(self, i):
        try:
            self.attributes("-alpha", min(1.0, (i + 1) / 10))
        except Exception:
            return
        if i < 9:
            self.after(16, lambda: self._fade(i + 1))

    def _avatar(self, size=40):
        for name in ("source.png", "logo.png", ICON_FILE):
            try:
                p = resource_path(name)
                if os.path.exists(p):
                    img = crop_square(p, size)
                    self._avatar_image = ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
                    return self._avatar_image
            except Exception:
                continue
        return None

    # ------------------------------------------------------------
    # shell
    # ------------------------------------------------------------
    def _build_shell(self):
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_rail()

        self.secondary = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=0, width=282)
        self.secondary.grid(row=0, column=1, sticky="ns")
        self.secondary.grid_propagate(False)
        self.secondary.grid_rowconfigure(1, weight=1)
        self.secondary.grid_columnconfigure(0, weight=1)

        self.workspace = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.workspace.grid(row=0, column=2, sticky="nsew")
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_log()

        self.secondary_views = {}
        self.secondary_host = ctk.CTkFrame(self.secondary, fg_color="transparent")
        self.secondary_host.grid(row=1, column=0, sticky="nsew", padx=0, pady=(4, 0))
        self.secondary_host.grid_rowconfigure(0, weight=1)
        self.secondary_host.grid_columnconfigure(0, weight=1)

        self.views = {}
        self.view_host = ctk.CTkFrame(self.workspace, fg_color="transparent")
        self.view_host.grid(row=1, column=0, sticky="nsew")
        self.view_host.grid_rowconfigure(0, weight=1)
        self.view_host.grid_columnconfigure(0, weight=1)

    def _build_rail(self):
        self.rail = ctk.CTkFrame(self, fg_color=ACCENT, corner_radius=0, width=60)
        self.rail.grid(row=0, column=0, sticky="ns")
        self.rail.grid_propagate(False)
        self.rail.grid_rowconfigure(7, weight=1)

        self.menu_btn = ctk.CTkButton(
            self.rail, text="\u2630", width=40, height=36, corner_radius=9,
            fg_color="transparent", hover_color=HOVER, text_color=ACCENT_ACTIVE,
            font=("Segoe UI Symbol", 18), command=self._toggle_sidebar)
        self.menu_btn.grid(row=0, column=0, pady=(14, 18))

        self.nav_indicator = ctk.CTkFrame(self.rail, width=4, height=26, corner_radius=2,
                                         fg_color=ACCENT_ACTIVE)
        self.nav_indicator.place(x=0, y=70)

        self.nav_buttons = {}
        items = [
            ("combos", "\u2694", "Combos"),
            ("presets", "\u2605", "Presets"),
            ("bounty", "\u25c9", "Bounty"),
            ("settings", "\u2699", "Settings"),
            ("help", "?", "Help"),
            ("about", "i", "About"),
        ]
        for i, (key, glyph, label) in enumerate(items):
            btn = ctk.CTkButton(
                self.rail, text=glyph, width=42, height=42, corner_radius=10,
                fg_color="transparent", hover_color=HOVER, text_color=ACCENT_ACTIVE,
                font=("Segoe UI Symbol", 19),
                command=lambda k=key: self._show_view(k))
            btn.grid(row=1 + i, column=0, pady=3)
            Tooltip(btn, label)
            self.nav_buttons[key] = btn

        avatar = self._avatar()
        if avatar is not None:
            self.avatar = ctk.CTkLabel(self.rail, text="", image=avatar, width=44, height=44)
        else:
            self.avatar = ctk.CTkLabel(self.rail, text="G", width=44, height=44,
                                      corner_radius=22, fg_color=HOVER,
                                      text_color=ACCENT_ACTIVE,
                                      font=("Segoe UI", 18, "bold"))
        self.avatar.grid(row=8, column=0, pady=(0, 16))
        Tooltip(self.avatar, APP_NAME)

    def _toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        if self.sidebar_visible:
            self.secondary.grid()
        else:
            self.secondary.grid_remove()
        self._animate_workspace()

    def _build_header(self):
        self.header = ctk.CTkFrame(self.workspace, fg_color="transparent", height=62)
        self.header.grid(row=0, column=0, sticky="ew", padx=(18, 18), pady=(14, 4))
        self.header.grid_columnconfigure(1, weight=1)

        self.view_title = ctk.CTkLabel(self.header, text="Combos", font=("Segoe UI", 20, "bold"),
                                      text_color=TEXT)
        self.view_title.grid(row=0, column=0, sticky="w")

        pills = ctk.CTkFrame(self.header, fg_color="transparent")
        pills.grid(row=0, column=2, sticky="e")
        self.status_pill = ctk.CTkLabel(pills, text="ARMED", font=FONT_SMALL, fg_color=SUCCESS,
                                       text_color="#08110B", corner_radius=8, padx=10, pady=3)
        self.status_pill.pack(side="left", padx=4)
        self.guard_pill = ctk.CTkLabel(pills, text="ROBLOX GUARD", font=FONT_SMALL, text_color=SUCCESS,
                                      fg_color=PANEL_ALT, corner_radius=8, padx=9, pady=3)
        self.guard_pill.pack(side="left", padx=4)

        self.hotkey_lbl = ctk.CTkLabel(self.header, text="HOME arm  \u00b7  F10 pause  \u00b7  F12 kill",
                                      font=("Segoe UI", 9), text_color=MUTED)
        self.hotkey_lbl.grid(row=1, column=0, sticky="w", pady=(2, 0))

        # Cheap transition target: a small accent line, not the whole view.
        self.title_accent = tk.Frame(self.header, height=3, width=220, bg=ACCENT)
        self.title_accent.grid(row=2, column=0, sticky="w", pady=(3, 0))

        self.toast_lbl = ctk.CTkLabel(self.header, text="", font=("Segoe UI", 9, "bold"),
                                     text_color=SUCCESS)
        self.toast_lbl.grid(row=1, column=1, sticky="e", padx=8)

        actions = ctk.CTkFrame(self.header, fg_color="transparent")
        actions.grid(row=1, column=2, sticky="e", pady=(2, 0))
        self.pause_btn = ctk.CTkButton(actions, text="Pause", width=66, height=24,
                                      corner_radius=7, fg_color=WARN, hover_color="#B66A20",
                                      text_color="#111113", font=("Segoe UI", 9, "bold"),
                                      command=self._toggle_pause)
        self.pause_btn.pack(side="left", padx=3)
        ctk.CTkButton(actions, text="Kill", width=62, height=24, corner_radius=7,
                      fg_color=ACCENT, hover_color=HOVER, text_color=TEXT,
                      font=("Segoe UI", 9), command=self._kill_all).pack(side="left", padx=3)
        ctk.CTkButton(actions, text="Log", width=62, height=24, corner_radius=7,
                      fg_color=PANEL_ALT, hover_color=PANEL_SOFT, text_color=TEXT,
                      font=("Segoe UI", 9), command=self._toggle_log).pack(side="left", padx=3)

    def _toggle_pause(self):
        self.engine.pause(None, True)
        self._update_status_pills()

    def _kill_all(self):
        self.engine.kill_switch()
        self._update_status_pills()

    def _build_log(self):
        self.log_frame = ctk.CTkFrame(self.workspace, fg_color=PANEL, corner_radius=12,
                                     border_width=1, border_color=BORDER)
        self.log_frame.grid(row=2, column=0, sticky="ew", padx=18, pady=(4, 14))
        self.log_frame.grid_columnconfigure(0, weight=1)
        lh = ctk.CTkFrame(self.log_frame, fg_color="transparent")
        lh.grid(row=0, column=0, sticky="ew", padx=10, pady=(6, 0))
        ctk.CTkLabel(lh, text="LOG", font=FONT_SMALL, text_color=MUTED).pack(side="left")
        ctk.CTkButton(lh, text="Clear", width=52, height=22, corner_radius=6,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", text_color=TEXT,
                      command=self.clear_log).pack(side="right")
        self.log_box = ctk.CTkTextbox(self.log_frame, height=86, font=FONT_MONO,
                                      fg_color="#0C0D11", text_color="#D7DCE5",
                                      border_width=0, corner_radius=8)
        self.log_box.grid(row=1, column=0, sticky="ew", padx=10, pady=(4, 8))
        self.log_visible = True

    def _toggle_log(self):
        self.log_visible = not self.log_visible
        if self.log_visible:
            self.log_frame.grid()
        else:
            self.log_frame.grid_remove()

    # ------------------------------------------------------------
    # views & transitions
    # ------------------------------------------------------------
    def _add_view(self, key):
        frame = ctk.CTkFrame(self.view_host, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="nsew")
        self.views[key] = frame
        return frame

    def _show_view(self, key):
        if key not in self.views:
            return
        self.nav_key = key
        view = self.views[key]
        for k, v in self.views.items():
            if k == key:
                v.grid()
            else:
                v.grid_remove()
        self._set_nav_active(key)
        self._show_secondary(key)
        self.view_title.configure(text={
            "combos": "Combos", "presets": "Presets", "bounty": "Bounty",
            "settings": "Settings", "help": "Help", "about": "About",
        }.get(key, key.title()))
        if key == "presets":
            self._refresh_preset_results()
        self._animate_view(view)

    def _animate_view(self, widget=None):
        if self._transition_job:
            try:
                self.after_cancel(self._transition_job)
            except Exception:
                pass
            self._transition_job = None

        if not self.cfg.get("settings", {}).get("smooth_transitions", True):
            try:
                self.title_accent.configure(width=220)
            except Exception:
                pass
            return

        # Animating the heavy view forces a full layout pass per frame.
        # A tiny accent line gives the same snappy feel for almost no cost,
        # and cancelling the previous job means rapid clicks never queue up.
        widths = [24, 70, 130, 185, 220]

        def step(i=0):
            self._transition_job = None
            if i >= len(widths):
                return
            try:
                self.title_accent.configure(width=widths[i])
                self._transition_job = self.after(14, lambda: step(i + 1))
            except Exception:
                pass
        step(0)

    def _animate_workspace(self):
        self._animate_view(self.workspace)

    def _set_nav_active(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=HOVER, text_color=ACCENT_ACTIVE)
            else:
                btn.configure(fg_color="transparent", text_color=ACCENT_ACTIVE)
        btn = self.nav_buttons.get(key)
        if btn:
            try:
                self.nav_indicator.place(x=0, y=btn.winfo_y() + 8)
            except Exception:
                pass

    def _show_secondary(self, key):
        for k, frame in self.secondary_views.items():
            if k == key:
                frame.grid()
            else:
                frame.grid_remove()

    def _add_secondary(self, key):
        frame = ctk.CTkFrame(self.secondary_host, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.grid_columnconfigure(0, weight=1)
        self.secondary_views[key] = frame
        return frame

    # ------------------------------------------------------------
    # build views
    # ------------------------------------------------------------
    def _build_views(self):
        self._build_combos_secondary()
        self._build_presets_secondary()
        self._build_bounty_secondary()
        self._build_settings_secondary()
        self._build_about_secondary()

        self._build_combos_view(self._add_view("combos"))
        self._build_presets_view(self._add_view("presets"))
        self._build_bounty_view(self._add_view("bounty"))
        self._build_settings_view(self._add_view("settings"))
        self._build_help_view(self._add_view("help"))
        self._build_about_view(self._add_view("about"))

        self.bind_all("<Delete>", self._on_delete_key)
        self.bind_all("<Control-z>", self._on_ctrl_z)
        self.bind_all("<Control-y>", self._on_ctrl_y)
        self.bind_all("<Control-k>", self._on_search_shortcut)
        self.bind_all("<slash>", self._on_slash_shortcut)
        self.bind_all("<Control-s>", self._on_ctrl_s)
        self.bind_all("<Control-n>", self._on_ctrl_n)
        self.bind_all("<Control-d>", self._on_ctrl_d)
        self.bind_all("<Control-r>", self._on_ctrl_r)
        self.bind_all("<Control-f>", self._on_ctrl_f)
        self.bind_all("<Control-c>", self._on_ctrl_c)
        self.bind_all("<Control-v>", self._on_ctrl_v)

    # ============================================================
    # COMBOS - secondary column
    # ============================================================
    def _build_combos_secondary(self):
        frame = self._add_secondary("combos")
        frame.grid_rowconfigure(3, weight=1)

        profile_card = ctk.CTkFrame(frame, fg_color=PANEL_ALT, corner_radius=10,
                                    border_width=1, border_color=BORDER)
        profile_card.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        profile_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(profile_card, text="PROFILE", font=("Segoe UI", 8, "bold"),
                     text_color=MUTED).grid(row=0, column=0, columnspan=3, sticky="w", padx=10, pady=(8, 0))
        self.profile_var = ctk.StringVar()
        self.profile_menu = ctk.CTkOptionMenu(
            profile_card, variable=self.profile_var, values=["Default"], command=self.switch_profile,
            fg_color=PANEL_SOFT, button_color=ACCENT, button_hover_color=HOVER,
            dropdown_fg_color=PANEL_ALT, text_color=TEXT, height=28)
        self.profile_menu.grid(row=1, column=0, sticky="ew", padx=(10, 4), pady=(4, 10))
        ctk.CTkButton(profile_card, text="+", width=28, height=28, command=self._show_profile_add,
                      fg_color=PANEL_SOFT, hover_color=HOVER, border_width=1,
                      border_color=BORDER).grid(row=1, column=1, padx=2, pady=(4, 10))
        ctk.CTkButton(profile_card, text="-", width=28, height=28, command=self.del_profile,
                      fg_color=ACCENT_DARK, hover_color=HOVER, border_width=1,
                      border_color="#5A1D24").grid(row=1, column=2, padx=(2, 10), pady=(4, 10))

        self.profile_add_row = ctk.CTkFrame(frame, fg_color=PANEL_ALT, corner_radius=10,
                                           border_width=1, border_color=BORDER)
        self.profile_add_row.grid_columnconfigure(0, weight=1)
        self.profile_new_entry = ctk.CTkEntry(self.profile_add_row, placeholder_text="New profile name",
                                             fg_color=PANEL_SOFT, border_color=BORDER, height=28)
        self.profile_new_entry.grid(row=0, column=0, sticky="ew", padx=(10, 4), pady=8)
        ctk.CTkButton(self.profile_add_row, text="OK", width=40, height=28,
                      command=self.new_profile, fg_color=ACCENT, hover_color=HOVER).grid(row=0, column=1, padx=(0, 4))
        ctk.CTkButton(self.profile_add_row, text="X", width=28, height=28,
                      command=self._hide_profile_add, fg_color=PANEL_SOFT,
                      hover_color=PANEL_ALT).grid(row=0, column=2, padx=(0, 8))

        head = ctk.CTkFrame(frame, fg_color="transparent")
        head.grid(row=2, column=0, sticky="ew", padx=14, pady=(8, 2))
        ctk.CTkLabel(head, text="MACROS", font=("Segoe UI", 9, "bold"),
                     text_color=MUTED).pack(side="left")
        ctk.CTkButton(head, text="\u25b2", width=22, height=22, command=lambda: self.move_macro(-1),
                      fg_color=PANEL_SOFT, hover_color=HOVER, border_width=1,
                      border_color=BORDER).pack(side="left", padx=(6, 0))
        ctk.CTkButton(head, text="\u25bc", width=22, height=22, command=lambda: self.move_macro(1),
                      fg_color=PANEL_SOFT, hover_color=HOVER, border_width=1,
                      border_color=BORDER).pack(side="left", padx=2)
        ctk.CTkButton(head, text="Del", width=32, height=22, command=self.del_macro,
                      fg_color=ACCENT_DARK, hover_color=HOVER, border_width=1,
                      border_color="#5A1D24").pack(side="right", padx=(2, 0))
        ctk.CTkButton(head, text="Dup", width=32, height=22, command=self.dup_macro,
                      fg_color=PANEL_SOFT, hover_color=HOVER, border_width=1,
                      border_color=BORDER).pack(side="right", padx=(2, 0))
        ctk.CTkButton(head, text="+", width=26, height=22, command=self.add_macro,
                      fg_color=PANEL_SOFT, hover_color=HOVER, border_width=1,
                      border_color=BORDER).pack(side="right")

        self.macro_scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        self.macro_scroll.grid(row=3, column=0, sticky="nsew", padx=8, pady=(2, 10))
        self.macro_scroll.grid_columnconfigure(0, weight=1)

    def _show_profile_add(self):
        self.profile_add_row.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 4))
        self.profile_new_entry.focus_set()

    def _hide_profile_add(self):
        self.profile_add_row.grid_remove()

    # ============================================================
    # COMBOS - workspace
    # ============================================================
    def _build_combos_view(self, view):
        view.grid_columnconfigure(0, weight=1)
        view.grid_rowconfigure(2, weight=1)

        # telemetry strip
        tele = ctk.CTkFrame(view, fg_color=PANEL_ALT, corner_radius=12,
                           border_width=1, border_color=BORDER)
        tele.grid(row=0, column=0, sticky="ew", padx=18, pady=(4, 8))
        for i in range(4):
            tele.grid_columnconfigure(i, weight=1)
        self.tel_steps = self._telemetry_cell(tele, 0, "STEPS", "0")
        self.tel_duration = self._telemetry_cell(tele, 1, "EST. DURATION", "0 ms")
        self.tel_trigger = self._telemetry_cell(tele, 2, "TRIGGER", "-")
        self.tel_guard = self._telemetry_cell(tele, 3, "ROBLOX GUARD", "ON")

        # editor card
        editor = ctk.CTkFrame(view, fg_color=PANEL, corner_radius=12,
                              border_width=1, border_color=BORDER)
        editor.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 8))
        editor.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(editor, text="Name", font=FONT_SMALL, text_color=MUTED).grid(
            row=0, column=0, padx=(12, 4), pady=(10, 4), sticky="w")
        self.name_entry = ctk.CTkEntry(editor, font=FONT, fg_color=PANEL_SOFT,
                                      border_color=BORDER, text_color=TEXT, height=30)
        self.name_entry.grid(row=0, column=1, padx=4, pady=(10, 4), sticky="ew")
        self.enabled_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(editor, text="Enabled", variable=self.enabled_var, command=self.apply_fields,
                      font=FONT_SMALL, text_color=TEXT, progress_color=ACCENT,
                      button_color=TEXT, button_hover_color=TEXT).grid(row=0, column=2, padx=8, pady=(10, 4))
        ctk.CTkButton(editor, text="Save Macro", width=96, height=30, command=self.apply_fields,
                      fg_color=ACCENT, hover_color=HOVER).grid(row=0, column=3, padx=(4, 12), pady=(10, 4))

        r2 = ctk.CTkFrame(editor, fg_color="transparent")
        r2.grid(row=1, column=0, columnspan=4, sticky="ew", padx=8, pady=2)
        ctk.CTkLabel(r2, text="Trigger", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(4, 2))
        self.trig_type = ctk.StringVar(value="keyboard")
        ctk.CTkOptionMenu(r2, variable=self.trig_type, values=["keyboard", "mouse"], width=92,
                          height=28, fg_color=PANEL_SOFT, button_color=ACCENT,
                          button_hover_color=HOVER, dropdown_fg_color=PANEL_ALT,
                          command=lambda _: self.apply_fields()).pack(side="left", padx=2)
        self.trig_key = ctk.StringVar(value="r")
        self.trig_entry = ctk.CTkEntry(r2, textvariable=self.trig_key, width=112, height=28,
                                      fg_color=PANEL_SOFT, border_color=BORDER)
        self.trig_entry.pack(side="left", padx=2)
        self.cap_btn = ctk.CTkButton(r2, text="Press Key...", width=88, height=28,
                                    command=self.capture_trigger, fg_color=PANEL_SOFT,
                                    hover_color="#2A2F3A", border_width=1, border_color=BORDER)
        self.cap_btn.pack(side="left", padx=2)
        ctk.CTkLabel(r2, text="Mode", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(10, 2))
        self.mode_var = ctk.StringVar(value="Run Once")
        ctk.CTkOptionMenu(r2, variable=self.mode_var, values=["Run Once", "Hold to Repeat", "Toggle Loop"],
                          width=132, height=28, fg_color=PANEL_SOFT, button_color=ACCENT,
                          button_hover_color=HOVER, dropdown_fg_color=PANEL_ALT,
                          command=lambda _: self.apply_fields()).pack(side="left", padx=2)
        self.suppress_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(r2, text="Suppress", variable=self.suppress_var, command=self.apply_fields,
                        font=FONT_SMALL, text_color=TEXT, fg_color=ACCENT, hover_color=HOVER,
                        border_color=BORDER, checkbox_width=18, checkbox_height=18).pack(side="left", padx=(10, 2))
        self.record_btn = ctk.CTkButton(r2, text="Record", width=80, height=28,
                                       command=self.toggle_record, fg_color=ACCENT, hover_color=HOVER)
        self.record_btn.pack(side="left", padx=(10, 2))
        ctk.CTkButton(r2, text="Test Fire", width=78, height=28, command=self.test_fire,
                      fg_color=ACCENT_DARK, hover_color=HOVER, border_width=1,
                      border_color="#5A1D24").pack(side="right", padx=4)

        r3 = ctk.CTkFrame(editor, fg_color="transparent")
        r3.grid(row=2, column=0, columnspan=4, sticky="ew", padx=8, pady=(6, 2))
        ctk.CTkLabel(r3, text="STEPS", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(4, 6))
        for txt, cmd, fg, hv in [
            ("Add", self.add_step, ACCENT, HOVER),
            ("Delete", self.del_step, ACCENT_DARK, HOVER),
            ("Up", lambda: self.move_step(-1), PANEL_SOFT, "#2A2F3A"),
            ("Down", lambda: self.move_step(1), PANEL_SOFT, "#2A2F3A"),
            ("Undo", self.undo_steps, PANEL_SOFT, "#2A2F3A"),
            ("Redo", self.redo_steps, PANEL_SOFT, "#2A2F3A"),
            ("Dry Run", self.dry_run, ACCENT_DARK, HOVER),
        ]:
            ctk.CTkButton(r3, text=txt, width=60 if txt != "Dry Run" else 68, height=26,
                          command=cmd, fg_color=fg, hover_color=hv, border_width=1,
                          border_color=BORDER).pack(side="left", padx=3)
        r4 = ctk.CTkFrame(editor, fg_color="transparent")
        r4.grid(row=3, column=0, columnspan=4, sticky="ew", padx=8, pady=(0, 6))
        ctk.CTkLabel(r4, text="Template", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(4, 4))
        self.tpl_var = ctk.StringVar(value=list(TEMPLATES.keys())[0])
        ctk.CTkOptionMenu(r4, variable=self.tpl_var, values=list(TEMPLATES.keys()), width=200,
                          height=26, fg_color=PANEL_SOFT, button_color=ACCENT,
                          button_hover_color=HOVER, dropdown_fg_color=PANEL_ALT).pack(side="left", padx=2)
        ctk.CTkButton(r4, text="Insert", width=54, height=26, command=self.insert_template,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER).pack(side="left", padx=2)
        ctk.CTkLabel(r4, text="Slots", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(10, 2))
        self.slot_a = ctk.StringVar(value="1")
        self.slot_b = ctk.StringVar(value="2")
        ctk.CTkEntry(r4, textvariable=self.slot_a, width=34, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=2)
        ctk.CTkLabel(r4, text="->", text_color=MUTED).pack(side="left")
        ctk.CTkEntry(r4, textvariable=self.slot_b, width=34, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=2)
        ctk.CTkButton(r4, text="Shift", width=50, height=26, command=self.shift_slots,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER).pack(side="left", padx=2)
        ctk.CTkLabel(r4, text="Offset", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(10, 2))
        self.offset_var = ctk.StringVar(value="0")
        ctk.CTkEntry(r4, textvariable=self.offset_var, width=48, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=2)
        ctk.CTkButton(r4, text="Apply", width=50, height=26, command=self.apply_offset,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER).pack(side="left", padx=2)

        self.step_scroll = ctk.CTkScrollableFrame(view, fg_color=PANEL, corner_radius=12,
                                                 border_width=1, border_color=BORDER)
        self.step_scroll.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 8))
        self.step_scroll.grid_columnconfigure(0, weight=1)
        try:
            self.step_scroll._parent_canvas.bind("<Delete>", self._on_delete_key, add="+")
        except Exception:
            pass

        banner = ctk.CTkFrame(view, fg_color=PANEL_ALT, corner_radius=10,
                             border_width=1, border_color=BORDER)
        banner.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 12))
        ctk.CTkLabel(banner, text="Tip: select steps and press Delete. Ctrl+Z undoes.",
                     font=("Segoe UI", 9), text_color=MUTED).pack(side="left", padx=12, pady=8)
        ctk.CTkButton(banner, text="Export Macro", width=100, height=26, command=self.export_macro,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER).pack(side="right", padx=(4, 10), pady=6)
        ctk.CTkButton(banner, text="Save as Preset", width=108, height=26,
                      command=self.save_macro_as_preset, fg_color=PANEL_SOFT,
                      hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER).pack(side="right", padx=4, pady=6)
        ctk.CTkButton(banner, text="Save Steps", width=86, height=26, command=self.apply_steps,
                      fg_color=ACCENT, hover_color=HOVER).pack(side="right", padx=4, pady=6)

    def _telemetry_cell(self, parent, col, caption, value):
        cell = ctk.CTkFrame(parent, fg_color="transparent")
        cell.grid(row=0, column=col, sticky="w", padx=14, pady=8)
        ctk.CTkLabel(cell, text=caption, font=("Segoe UI", 7, "bold"),
                     text_color=MUTED).pack(anchor="w")
        lbl = ctk.CTkLabel(cell, text=value, font=("Segoe UI", 11, "bold"), text_color=TEXT)
        lbl.pack(anchor="w")
        return lbl

    # ============================================================
    # COMBOS - data / actions (ported from the original app)
    # ============================================================
    def current_macros(self):
        return self.cfg["profiles"][self.cfg["active_profile"]].setdefault("macros", [])

    def current_macro(self):
        ms = self.current_macros()
        if self.sel_macro is None or not (0 <= self.sel_macro < len(ms)):
            return None
        return ms[self.sel_macro]

    def _refresh_profiles(self):
        names = list(self.cfg["profiles"].keys())
        self.profile_menu.configure(values=names)
        self.profile_var.set(self.cfg["active_profile"])

    def switch_profile(self, name):
        if name not in self.cfg["profiles"]:
            return
        self._commit()
        self.cfg["active_profile"] = name
        self.sel_macro = 0 if self.current_macros() else None
        self.undo.clear()
        self.redo.clear()
        self._refresh_macros()
        self._schedule_save()
        self._schedule_hooks()

    def new_profile(self):
        name = (self.profile_new_entry.get() or "").strip()
        if not name or name in self.cfg["profiles"]:
            return
        self.cfg["profiles"][name] = {"macros": []}
        self.cfg["active_profile"] = name
        self.sel_macro = None
        self.profile_new_entry.delete(0, "end")
        self._hide_profile_add()
        self._refresh_profiles()
        self._refresh_macros()
        self._schedule_save()
        self._schedule_hooks()

    def del_profile(self):
        if len(self.cfg["profiles"]) <= 1:
            self.log("Cannot delete the last profile.")
            return
        del self.cfg["profiles"][self.cfg["active_profile"]]
        self.cfg["active_profile"] = next(iter(self.cfg["profiles"].keys()))
        self.sel_macro = 0 if self.current_macros() else None
        self._refresh_profiles()
        self._refresh_macros()
        self._schedule_save()
        self._schedule_hooks()

    def _refresh_macros(self, reload_editor=True):
        for w in self.macro_scroll.winfo_children():
            try:
                w.destroy()
            except Exception:
                pass
        self.macro_rows.clear()
        ms = self.current_macros()
        if ms and (self.sel_macro is None or self.sel_macro >= len(ms)):
            self.sel_macro = 0
        if not ms:
            self.sel_macro = None

        row = 0
        for group, pred in (("ACTIVE", lambda m: m.get("enabled", True)),
                           ("SAVED", lambda m: not m.get("enabled", True))):
            items = [(i, m) for i, m in enumerate(ms) if pred(m)]
            if not items:
                continue
            ctk.CTkLabel(self.macro_scroll, text=group, font=("Segoe UI", 8, "bold"),
                         text_color=MUTED).grid(row=row, column=0, sticky="w", padx=6, pady=(8, 2))
            row += 1
            for i, m in items:
                self._macro_card(i, m, row)
                row += 1

        if not ms:
            ctk.CTkLabel(self.macro_scroll, text="No macros yet.\nPress + to create one.",
                         text_color=MUTED, font=FONT_SMALL, justify="left").grid(
                row=0, column=0, sticky="w", padx=8, pady=12)
        if reload_editor:
            self._load_macro()

    def _macro_card(self, idx, m, row):
        selected = idx == self.sel_macro
        card = ctk.CTkFrame(self.macro_scroll, fg_color=PANEL_SOFT if selected else PANEL_ALT,
                           corner_radius=10, border_width=1,
                           border_color=ACCENT if selected else BORDER)
        card.grid(row=row, column=0, sticky="ew", padx=3, pady=3)
        card.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 0))
        top.grid_columnconfigure(0, weight=1)
        name = ctk.CTkLabel(top, text=m.get("name", "Macro"), font=("Segoe UI", 10, "bold"),
                            text_color=TEXT, anchor="w")
        name.grid(row=0, column=0, sticky="w")
        armed = m.get("enabled", True)
        conflict = armed and norm_key(m.get("trigger", {}).get("key", "")) in self.trigger_conflicts
        dot = ctk.CTkLabel(top, text="!" if conflict else "\u25cf",
                           font=("Segoe UI", 9, "bold"),
                           text_color=WARN if conflict else (SUCCESS if armed else MUTED))
        dot.grid(row=0, column=1, sticky="e")
        if conflict:
            Tooltip(dot, "Another enabled macro uses this same trigger key.")

        meta = ctk.CTkFrame(card, fg_color="transparent")
        meta.grid(row=1, column=0, sticky="ew", padx=10, pady=(2, 8))
        key = key_disp(m.get("trigger", {}).get("key", ""))
        ctk.CTkLabel(meta, text=key, font=("Segoe UI", 8, "bold"), text_color=TEXT,
                     fg_color=PANEL, corner_radius=5, padx=6).pack(side="left")
        ctk.CTkLabel(meta, text=f"{len(m.get('steps', []))} steps \u00b7 {m.get('mode', '')}",
                     font=("Segoe UI", 8), text_color=MUTED).pack(side="left", padx=6)

        for w in (card, top, name, meta):
            w.bind("<Button-1>", lambda e, i=idx: self.select_macro(i))
            w.bind("<Enter>", lambda e, c=card, s=selected: None if s else c.configure(fg_color=PANEL_SOFT))
            w.bind("<Leave>", lambda e, c=card, s=selected: None if s else c.configure(fg_color=PANEL_ALT))
        self.macro_rows.append(card)

    def select_macro(self, idx):
        self._focus_area = "macros"
        if idx == self.sel_macro:
            self._focus_macros()
            return
        self._commit()
        self.sel_macro = idx
        self.sel_steps.clear()
        self.undo.clear()
        self.redo.clear()
        self._refresh_macros()
        self._focus_macros()

    def add_macro(self):
        ms = self.current_macros()
        m = {"name": f"Macro {len(ms) + 1}", "enabled": True,
             "trigger": {"type": "keyboard", "key": "f6"}, "suppress": False,
             "mode": "Run Once",
             "steps": [{"key": "e", "hold_ms": 0, "delay_after_ms": 100, "jitter_ms": 0}]}
        ms.append(m)
        self.sel_macro = len(ms) - 1
        self.sel_steps.clear()
        self.undo.clear()
        self.redo.clear()
        self._schedule_save()
        self._refresh_macros()
        self._schedule_hooks()
        self.log(f"Added {m['name']}")

    def dup_macro(self):
        m = self.current_macro()
        if not m:
            return
        self._commit()
        n = copy.deepcopy(m)
        n["name"] = f"{m.get('name', 'Macro')} Copy"
        self.current_macros().append(n)
        self.sel_macro = len(self.current_macros()) - 1
        self.undo.clear()
        self.redo.clear()
        self._schedule_save()
        self._refresh_macros()
        self._schedule_hooks()

    def move_macro(self, direction):
        ms = self.current_macros()
        if self.sel_macro is None:
            return
        i, j = self.sel_macro, self.sel_macro + direction
        if 0 <= i < len(ms) and 0 <= j < len(ms):
            self._commit()
            ms[i], ms[j] = ms[j], ms[i]
            self.sel_macro = j
            self._schedule_save()
            self._refresh_macros()
            self._schedule_hooks()

    def del_macro(self):
        ms = self.current_macros()
        if self.sel_macro is None or not (0 <= self.sel_macro < len(ms)):
            return
        name = ms[self.sel_macro].get("name", "Macro")
        if messagebox.askokcancel("Delete macro", f"Delete {name}?", parent=self) is False:
            return
        del ms[self.sel_macro]
        self.sel_macro = min(self.sel_macro, len(ms) - 1) if ms else None
        self.sel_steps.clear()
        self.undo.clear()
        self.redo.clear()
        self._schedule_save()
        self._refresh_macros()
        self._schedule_hooks()
        self.log(f"Deleted {name}")

    def export_macro(self):
        m = self.current_macro()
        if not m:
            return
        self._commit()
        p = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")],
                                        initialfile=f"{m.get('name', 'macro').replace(' ', '_').lower()}.json")
        if p:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(m, f, indent=2)
            self.log(f"Exported: {p}")

    def import_macro(self):
        p = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not p:
            return
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            items = data["macros"] if isinstance(data, dict) and isinstance(data.get("macros"), list) else [data]
            for item in items:
                self.current_macros().append(self.cfg_mgr._norm_macro(item))
            self.sel_macro = len(self.current_macros()) - 1
            self._schedule_save()
            self._refresh_macros()
            self._schedule_hooks()
            self.log(f"Imported {len(items)} macro(s).")
        except Exception as e:
            self.log(f"Import failed: {e}")

    # ------------------------------------------------------------
    # editor fields
    # ------------------------------------------------------------
    def _load_macro(self):
        for r in self.step_rows:
            try:
                r[0].destroy()
            except Exception:
                pass
        self.step_rows.clear()
        self.sel_steps.clear()
        m = self.current_macro()
        if not m:
            self.name_entry.delete(0, "end")
            self.trig_key.set("")
            self._render_steps([])
            self._update_telemetry([])
            return
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, m.get("name", ""))
        self.enabled_var.set(bool(m.get("enabled", True)))
        self.trig_type.set(m.get("trigger", {}).get("type", "keyboard"))
        self.trig_key.set(str(m.get("trigger", {}).get("key", "")))
        self.mode_var.set(m.get("mode", "Run Once"))
        self.suppress_var.set(bool(m.get("suppress", False)))
        self._render_steps(m.get("steps", []))
        self._update_telemetry(m.get("steps", []))

    def _commit(self):
        if self.loading:
            return
        m = self.current_macro()
        if not m:
            return
        self._apply_fields(log=False)
        self._apply_steps(log=False, rerender=False)

    def apply_fields(self):
        self._apply_fields(log=True)
        self._schedule_hooks()

    def _apply_fields(self, log=True):
        m = self.current_macro()
        if not m:
            return
        t = self.trig_type.get()
        k = norm_key(self.trig_key.get().strip() or "r")
        if t == "mouse" and not k.startswith("mouse:"):
            if k in ("middle", "x1", "x2", "left", "right"):
                k = "mouse:" + k
        m["name"] = self.name_entry.get().strip() or "Unnamed"
        m["enabled"] = bool(self.enabled_var.get())
        m["trigger"] = {"type": t, "key": k}
        m["mode"] = self.mode_var.get()
        m["suppress"] = bool(self.suppress_var.get())
        self.trig_key.set(k)
        self._schedule_save()
        self._update_telemetry(m.get("steps", []))
        if log:
            self.log(f"Saved macro: {m['name']}")
        self._refresh_macros(reload_editor=False)

    def capture_trigger(self):
        if self.capturing:
            return
        self.capturing = True
        self.cap_btn.configure(text="Press now...", fg_color=ACCENT)
        self.log("Capture: press a key or mouse button (Esc cancels).")

        def finish(name, typ):
            def do():
                if not self.capturing:
                    return
                self.capturing = False
                self._cleanup_capture()
                self.cap_btn.configure(text="Press Key...", fg_color=PANEL_SOFT)
                if not name:
                    return
                self.trig_type.set(typ)
                self.trig_key.set(name)
                self.apply_fields()
                self.log(f"Captured trigger: {name}")
            self.after(0, do)

        def on_key(e):
            try:
                if getattr(e, "event_type", "") != "down":
                    return
                n = norm_key(getattr(e, "name", ""))
                if n == "esc":
                    finish(None, "keyboard")
                elif n:
                    finish(n, "keyboard")
            except Exception:
                pass

        ignore = time.perf_counter() + 0.3

        def on_click(x, y, b, pressed):
            if not pressed or time.perf_counter() < ignore:
                return
            n = PM_TO_NAME.get(b)
            if n:
                finish(n, "mouse")

        try:
            self.cap_hook = kb.hook(on_key, suppress=False)
        except Exception:
            self.cap_hook = None
        try:
            self.cap_mouse = pm.Listener(on_click=on_click)
            self.cap_mouse.start()
        except Exception:
            self.cap_mouse = None
        self.after(8000, lambda: finish(None, "keyboard") if self.capturing else None)

    def _cleanup_capture(self):
        try:
            if self.cap_hook:
                kb.unhook(self.cap_hook)
        except Exception:
            pass
        self.cap_hook = None
        try:
            if self.cap_mouse:
                self.cap_mouse.stop()
        except Exception:
            pass
        self.cap_mouse = None

    def test_fire(self):
        m = self.current_macro()
        if not m:
            self.log("Select a macro first.")
            return
        self._commit()
        self.engine.test_fire(m)

    # ------------------------------------------------------------
    # steps
    # ------------------------------------------------------------
    def _render_steps(self, steps):
        for r in self.step_rows:
            try:
                r[0].destroy()
            except Exception:
                pass
        self.step_rows.clear()
        if self.sel_steps:
            self.sel_steps = {i for i in self.sel_steps if 0 <= i < len(steps)}

        head = tk.Frame(self.step_scroll, bg=PANEL)
        head.grid(row=0, column=0, sticky="ew", padx=6, pady=(6, 2))
        cols = [("#", 3), ("Key", 13), ("Hold ms", 7), ("Delay ms", 8), ("Jitter", 5),
                ("", 2), ("", 2), ("", 2), ("Note", 0)]
        for c, (title, width) in enumerate(cols):
            lbl = tk.Label(head, text=title, width=width, bg=PANEL, fg=MUTED,
                           font=("Segoe UI", 8, "bold"), anchor="w")
            lbl.grid(row=0, column=c, padx=2, sticky="w")
            if c == 8:
                head.grid_columnconfigure(c, weight=1)
        self.step_rows.append((head, None, None, None, None, None))

        for i, st in enumerate(steps, 1):
            idx = i - 1
            selected = idx in self.sel_steps
            row_bg = "#2A1219" if selected else PANEL
            row = tk.Frame(self.step_scroll, bg=row_bg)
            row.grid(row=i, column=0, sticky="ew", padx=6, pady=1)
            row.grid_columnconfigure(8, weight=1)

            num = tk.Button(row, text=str(i), width=2, bg=ACCENT if selected else PANEL_SOFT,
                            fg=TEXT, activebackground=HOVER, activeforeground=TEXT,
                            relief="flat", bd=0, font=("Segoe UI", 8, "bold"),
                            command=lambda ix=idx: self.select_step(ix))
            num.grid(row=0, column=0, padx=2, pady=2, sticky="ns")

            ke = self._step_entry(row, 13)
            ke.insert(0, str(st.get("key", "")))
            ke.grid(row=0, column=1, padx=2, pady=2)

            he = self._step_entry(row, 7)
            he.insert(0, str(int(st.get("hold_ms", 0))))
            he.grid(row=0, column=2, padx=2, pady=2)

            de = self._step_entry(row, 8)
            de.insert(0, str(int(st.get("delay_after_ms", 0))))
            de.grid(row=0, column=3, padx=2, pady=2)

            je = self._step_entry(row, 5)
            je.insert(0, str(int(st.get("jitter_ms", 0))))
            je.grid(row=0, column=4, padx=2, pady=2)

            for col, text, cmd, bg, active in [
                (5, "\u25b2", lambda ix=idx: self.move_step_at(ix, -1), PANEL_SOFT, HOVER),
                (6, "\u25bc", lambda ix=idx: self.move_step_at(ix, 1), PANEL_SOFT, HOVER),
                (7, "\u2715", lambda ix=idx: self.del_step_at(ix), ACCENT_DARK, HOVER),
            ]:
                tk.Button(row, text=text, width=2, bg=bg, fg=TEXT, activebackground=active,
                          activeforeground=TEXT, relief="flat", bd=0,
                          font=("Segoe UI", 8), command=cmd).grid(row=0, column=col, padx=1, pady=2)

            note = str(st.get("note", "") or "")
            note_lbl = tk.Label(row, text=note, bg=row_bg,
                                fg=WARN if note else MUTED, anchor="w",
                                font=("Segoe UI", 8), justify="left")
            note_lbl.grid(row=0, column=8, padx=6, sticky="w")
            if note:
                Tooltip(note_lbl, note)

            num.bind("<Control-Button-1>", lambda e, ix=idx: self.select_step(ix, additive=True))
            num.bind("<Shift-Button-1>", lambda e, ix=idx: self.select_step(ix, range_select=True))
            num.bind("<Delete>", self._on_delete_key, add="+")
            row.bind("<Button-1>", lambda e, ix=idx: self.select_step(ix))
            row.bind("<Control-Button-1>", lambda e, ix=idx: self.select_step(ix, additive=True))
            row.bind("<Shift-Button-1>", lambda e, ix=idx: self.select_step(ix, range_select=True))
            row.bind("<Delete>", self._on_delete_key, add="+")

            self.step_rows.append((row, ke, he, de, je, st))

    @staticmethod
    def _step_entry(parent, width):
        return tk.Entry(parent, width=width, bg="#0D1016", fg=TEXT, insertbackground=TEXT,
                        relief="flat", highlightthickness=1, highlightbackground=BORDER,
                        highlightcolor=ACCENT, font=("Segoe UI", 9))

    def select_step(self, idx, additive=False, range_select=False):
        self._focus_area = "steps"
        self._apply_steps(log=False, rerender=False)
        if range_select and self.sel_steps:
            lo = min(min(self.sel_steps), idx)
            hi = max(max(self.sel_steps), idx)
            self.sel_steps = set(range(lo, hi + 1))
        elif additive:
            if idx in self.sel_steps:
                self.sel_steps.discard(idx)
            else:
                self.sel_steps.add(idx)
        else:
            self.sel_steps = {idx}
        m = self.current_macro()
        if m:
            self._render_steps(m.get("steps", []))
        self._focus_steps()

    def _focus_steps(self):
        try:
            self.step_scroll._parent_canvas.focus_set()
        except Exception:
            try:
                self.step_scroll.focus_set()
            except Exception:
                pass

    def _focus_macros(self):
        try:
            self.macro_scroll._parent_canvas.focus_set()
        except Exception:
            pass

    def _collect_steps(self):
        out = []
        for _, ke, he, de, je, orig in self.step_rows[1:]:
            k = norm_key(ke.get().strip())
            delay = max(0, safe_int(de.get()))
            if not k:
                # Manual / wait steps have no key but must not be dropped.
                if orig and (orig.get("note") or delay > 0):
                    out.append({"key": "", "hold_ms": 0, "delay_after_ms": delay,
                                "jitter_ms": 0, "note": orig.get("note", "")})
                continue
            item = {"key": k, "hold_ms": max(0, safe_int(he.get())),
                    "delay_after_ms": delay, "jitter_ms": max(0, safe_int(je.get()))}
            if orig and orig.get("note"):
                item["note"] = orig.get("note")
            out.append(item)
        return out

    def apply_steps(self):
        self._apply_steps(log=True, rerender=True)

    def _apply_steps(self, log=True, rerender=True):
        m = self.current_macro()
        if not m:
            return
        if len(self.step_rows) > 1:
            m["steps"] = self._collect_steps()
        self._schedule_save()
        if rerender:
            self._render_steps(m.get("steps", []))
            self._update_telemetry(m.get("steps", []))
        if log:
            self.log("Steps saved.")

    def _compute_trigger_conflicts(self):
        counts = {}
        for m in self.current_macros():
            if not m.get("enabled", True):
                continue
            k = norm_key(m.get("trigger", {}).get("key", ""))
            if k:
                counts[k] = counts.get(k, 0) + 1
        self.trigger_conflicts = {k for k, n in counts.items() if n > 1}

    def fix_trigger_conflicts(self):
        changed = 0
        for _ in range(60):
            self._compute_trigger_conflicts()
            if not self.trigger_conflicts:
                break
            conflict = sorted(self.trigger_conflicts)[0]
            seen = False
            for m in self.current_macros():
                if not m.get("enabled", True):
                    continue
                if norm_key(m.get("trigger", {}).get("key", "")) != conflict:
                    continue
                if not seen:
                    seen = True
                    continue
                m.setdefault("trigger", {})["key"] = self._next_free_trigger()
                changed += 1
        self._compute_trigger_conflicts()
        self._schedule_save()
        self._refresh_macros()
        self._schedule_hooks()
        self._toast(f"Reassigned {changed} trigger(s)" if changed else "No trigger conflicts")

    def _update_telemetry(self, steps):
        try:
            self._compute_trigger_conflicts()
            total = sum(max(0, safe_int(s.get("hold_ms", 0))) + max(0, safe_int(s.get("delay_after_ms", 0)))
                        for s in steps)
            self.tel_steps.configure(text=str(len(steps)))
            self.tel_duration.configure(text=f"{total} ms")
            m = self.current_macro()
            if m:
                key = norm_key(m.get("trigger", {}).get("key", ""))
                conflict = key in self.trigger_conflicts
                self.tel_trigger.configure(
                    text=key_disp(key) + (" (!)" if conflict else ""),
                    text_color=WARN if conflict else TEXT)
            guard = self.cfg.get("settings", {}).get("roblox_only", True)
            self.tel_guard.configure(text="ON" if guard else "OFF",
                                     text_color=SUCCESS if guard else WARN)
        except Exception:
            pass

    def _push_undo(self):
        m = self.current_macro()
        if m:
            self.undo.append(copy.deepcopy(m.get("steps", [])))
            if len(self.undo) > 80:
                self.undo.pop(0)
            self.redo.clear()

    def add_step(self):
        m = self.current_macro()
        if not m:
            return
        self._apply_steps(log=False, rerender=False)
        self._push_undo()
        m.setdefault("steps", []).append({"key": "e", "hold_ms": 0, "delay_after_ms": 100, "jitter_ms": 0})
        self.sel_steps = {len(m["steps"]) - 1}
        self._schedule_save()
        self._render_steps(m["steps"])
        self._update_telemetry(m["steps"])

    def del_step(self):
        if self.sel_steps:
            self.del_selected_steps()
        else:
            m = self.current_macro()
            if m and m.get("steps"):
                self.del_step_at(len(m["steps"]) - 1)

    def del_step_at(self, idx):
        self.sel_steps = {idx}
        self.del_selected_steps()

    def del_selected_steps(self):
        m = self.current_macro()
        if not m or not self.sel_steps:
            return
        self._apply_steps(log=False, rerender=False)
        st = m.get("steps", [])
        indexes = sorted((i for i in self.sel_steps if 0 <= i < len(st)), reverse=True)
        if not indexes:
            return
        self._push_undo()
        removed = [st.pop(i) for i in indexes]
        self.sel_steps.clear()
        self._schedule_save()
        self._render_steps(st)
        self._update_telemetry(st)
        self.log(f"Deleted {len(removed)} step(s) - Ctrl+Z to undo.")

    def move_step(self, d):
        if self.sel_steps:
            self.move_step_at(min(self.sel_steps), d)
        else:
            m = self.current_macro()
            if m and m.get("steps"):
                self.move_step_at(len(m["steps"]) - 1, d)

    def move_step_at(self, idx, d):
        m = self.current_macro()
        if not m:
            return
        self._apply_steps(log=False, rerender=False)
        st = m.get("steps", [])
        i, j = idx, idx + d
        if 0 <= i < len(st) and 0 <= j < len(st):
            self._push_undo()
            st[i], st[j] = st[j], st[i]
            self.sel_steps = {j}
            self._schedule_save()
            self._render_steps(st)
            self._update_telemetry(st)

    def undo_steps(self):
        m = self.current_macro()
        if not m or not self.undo:
            return
        self._apply_steps(log=False, rerender=False)
        self.redo.append(copy.deepcopy(m.get("steps", [])))
        m["steps"] = self.undo.pop()
        self.sel_steps.clear()
        self._schedule_save()
        self._render_steps(m["steps"])
        self._update_telemetry(m["steps"])
        self.log("Undo.")

    def redo_steps(self):
        m = self.current_macro()
        if not m or not self.redo:
            return
        self._apply_steps(log=False, rerender=False)
        self.undo.append(copy.deepcopy(m.get("steps", [])))
        m["steps"] = self.redo.pop()
        self.sel_steps.clear()
        self._schedule_save()
        self._render_steps(m["steps"])
        self._update_telemetry(m["steps"])
        self.log("Redo.")

    def _in_text_input(self):
        try:
            w = self.focus_get()
        except Exception:
            return False
        if w is None:
            return False
        return isinstance(w, (tk.Entry, tk.Text, tk.Spinbox)) or \
            w.winfo_class() in ("Entry", "Text", "Spinbox", "TEntry", "TCombobox")

    def _on_delete_key(self, _=None):
        if self._in_text_input():
            return None
        if self.nav_key != "combos":
            return None
        if self.sel_steps:
            self.del_selected_steps()
        elif getattr(self, "_focus_area", "") == "macros":
            self.del_macro()
        else:
            self.del_selected_steps()
        return "break"

    def _on_ctrl_z(self, _=None):
        if self._in_text_input():
            return None
        if self.nav_key == "combos":
            self.undo_steps()
            return "break"
        return None

    def _on_ctrl_y(self, _=None):
        if self._in_text_input():
            return None
        if self.nav_key == "combos":
            self.redo_steps()
            return "break"
        return None

    def _on_ctrl_s(self, _=None):
        if self.nav_key == "combos":
            self.apply_steps()
            self._toast("Saved")
            return "break"
        return None

    def _on_ctrl_n(self, _=None):
        if not self._in_text_input():
            self.add_macro()
            return "break"
        return None

    def _on_ctrl_d(self, _=None):
        if not self._in_text_input():
            self.dup_macro()
            return "break"
        return None

    def _on_ctrl_r(self, _=None):
        if not self._in_text_input():
            self.test_fire()
            return "break"
        return None

    def _on_ctrl_f(self, _=None):
        if self._in_text_input():
            return None
        self._show_view("presets")
        try:
            self.preset_search_entry.focus_set()
        except Exception:
            pass
        return "break"

    def _on_ctrl_c(self, _=None):
        if self._in_text_input() or self.nav_key != "combos":
            return None
        self._apply_steps(log=False, rerender=False)
        m = self.current_macro()
        if not m or not self.sel_steps:
            return None
        self.step_clipboard = [copy.deepcopy(m["steps"][i]) for i in sorted(self.sel_steps)
                               if 0 <= i < len(m["steps"])]
        if self.step_clipboard:
            self._toast(f"Copied {len(self.step_clipboard)} step(s)")
        return "break"

    def _on_ctrl_v(self, _=None):
        if self._in_text_input() or self.nav_key != "combos":
            return None
        m = self.current_macro()
        if not m or not self.step_clipboard:
            return None
        self._apply_steps(log=False, rerender=False)
        self._push_undo()
        at = max(self.sel_steps) + 1 if self.sel_steps else len(m.get("steps", []))
        for i, st in enumerate(copy.deepcopy(self.step_clipboard)):
            m.setdefault("steps", []).insert(at + i, st)
        self.sel_steps = set(range(at, at + len(self.step_clipboard)))
        self._schedule_save()
        self._render_steps(m["steps"])
        self._update_telemetry(m["steps"])
        self._toast(f"Pasted {len(self.step_clipboard)} step(s)")
        return "break"

    def insert_template(self):
        m = self.current_macro()
        if not m:
            return
        tpl = copy.deepcopy(TEMPLATES.get(self.tpl_var.get(), []))
        if not tpl:
            return
        self._apply_steps(log=False, rerender=False)
        self._push_undo()
        m.setdefault("steps", []).extend(tpl)
        self._schedule_save()
        self._render_steps(m["steps"])
        self._update_telemetry(m["steps"])
        self.log("Template inserted.")

    def shift_slots(self):
        m = self.current_macro()
        if not m:
            return
        self._apply_steps(log=False, rerender=False)
        a, b = self.slot_a.get().strip(), self.slot_b.get().strip()
        if not (a.isdigit() and b.isdigit()):
            return
        self._push_undo()
        n = 0
        for s in m.get("steps", []):
            if str(s.get("key")) == a:
                s["key"] = b
                n += 1
        self._schedule_save()
        self._render_steps(m["steps"])
        self.log(f"Shifted {a}->{b} on {n} steps.")

    def apply_offset(self):
        m = self.current_macro()
        if not m:
            return
        self._apply_steps(log=False, rerender=False)
        d = safe_int(self.offset_var.get())
        self._push_undo()
        for s in m.get("steps", []):
            s["delay_after_ms"] = max(0, safe_int(s.get("delay_after_ms")) + d)
        self._schedule_save()
        self._render_steps(m["steps"])
        self._update_telemetry(m["steps"])
        self.log(f"Offset {d:+d}ms applied.")

    def dry_run(self):
        m = self.current_macro()
        if not m:
            return
        self._commit()
        self.engine.dry_run(m)

    # ============================================================
    # PRESETS - secondary column
    # ============================================================
    def _build_presets_secondary(self):
        frame = self._add_secondary("presets")
        frame.grid_rowconfigure(3, weight=1)

        search_card = ctk.CTkFrame(frame, fg_color=PANEL_ALT, corner_radius=10,
                                   border_width=1, border_color=BORDER)
        search_card.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        search_card.grid_columnconfigure(0, weight=1)
        self.preset_search_entry = ctk.CTkEntry(
            search_card, textvariable=self.preset_query,
            placeholder_text="Search weapons, fruits, styles, moves...",
            fg_color=PANEL_SOFT, border_color=BORDER, text_color=TEXT, height=30)
        self.preset_search_entry.grid(row=0, column=0, sticky="ew", padx=(8, 2), pady=8)
        self._preset_search_job = None
        self.preset_search_entry.bind("<KeyRelease>", self._on_search_key)
        self.preset_search_entry.bind("<Escape>", lambda e: self._clear_preset_search())
        ctk.CTkButton(search_card, text="\u00d7", width=28, height=30, command=self._clear_preset_search,
                      fg_color="transparent", hover_color=PANEL_SOFT, text_color=MUTED).grid(
            row=0, column=1, padx=(0, 8), pady=8)

        meta = ctk.CTkFrame(frame, fg_color="transparent")
        meta.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 2))
        self.preset_counter = ctk.CTkLabel(meta, text="Showing 0 of 88 presets",
                                          font=("Segoe UI", 9), text_color=MUTED)
        self.preset_counter.pack(side="left")

        self.preset_legacy_row = ctk.CTkFrame(frame, fg_color="transparent")
        self.preset_legacy_row.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 2))
        ctk.CTkLabel(self.preset_legacy_row, text="1 legacy preset hidden (likely broken)",
                     font=("Segoe UI", 8), text_color=MUTED).pack(side="left")
        ctk.CTkButton(self.preset_legacy_row, text="Show", width=44, height=18,
                      fg_color="transparent", hover_color=PANEL_SOFT, text_color=ACCENT,
                      font=("Segoe UI", 8),
                      command=lambda: (self.preset_show_broken.set(True), self._refresh_preset_results())).pack(
            side="left", padx=4)

        list_frame = tk.Frame(frame, bg=PANEL)
        list_frame.grid(row=3, column=0, sticky="nsew", padx=8, pady=(2, 10))
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        # A single Text widget renders the whole result list. Dozens of
        # composite card widgets made every search take seconds; text lines
        # with tags are effectively instant and scroll natively.
        self.preset_list = tk.Text(
            list_frame, wrap="none", bg=PANEL, fg=TEXT, bd=0, highlightthickness=0,
            font=("Segoe UI", 9), cursor="arrow", padx=6, pady=4, insertwidth=0,
            exportselection=False, takefocus=0)
        self.preset_list.grid(row=0, column=0, sticky="nsew")
        sb = tk.Scrollbar(list_frame, command=self.preset_list.yview, width=10,
                          bg=PANEL_ALT, troughcolor=PANEL, activebackground=ACCENT,
                          bd=0, relief="flat")
        sb.grid(row=0, column=1, sticky="ns")
        self.preset_list.configure(yscrollcommand=sb.set)
        self.preset_list.bind("<Button-1>", self._on_preset_list_click)
        self.preset_list.bind("<MouseWheel>",
                              lambda e: self.preset_list.yview_scroll(int(-e.delta / 120), "units"))
        self.preset_list.bind("<Key>", lambda e: "break")
        self._init_preset_list_tags()

    def _init_preset_list_tags(self):
        t = self.preset_list
        t.tag_configure("name", font=("Segoe UI", 10, "bold"), foreground=TEXT)
        t.tag_configure("meta", font=("Segoe UI", 8), foreground=MUTED)
        t.tag_configure("seq", font=("Consolas", 8), foreground=MUTED)
        t.tag_configure("id", font=("Segoe UI", 9, "bold"), foreground=ACCENT)
        t.tag_configure("hl", background="#4A1620", foreground="#FFE1E1",
                        font=("Segoe UI", 9, "bold"))
        t.tag_configure("selected", background=ACCENT_DARK)
        t.tag_configure("sep", foreground=BORDER)
        t.tag_configure("diff", foreground=WARN, font=("Segoe UI", 8, "bold"))

    def _refresh_presets(self):
        self._refresh_preset_results()

    def _on_search_key(self, _=None):
        # Rebuilding the result cards is the expensive part; coalesce rapid
        # keystrokes instead of queueing a rebuild per character.
        if self._preset_search_job:
            try:
                self.after_cancel(self._preset_search_job)
            except Exception:
                pass
        self._preset_search_job = self.after(110, self._refresh_preset_results)

    def _clear_preset_search(self):
        self.preset_query.set("")
        self._refresh_preset_results()
        try:
            self.preset_search_entry.focus_set()
        except Exception:
            pass

    def _on_search_shortcut(self, _=None):
        if self.nav_key == "presets":
            try:
                self.preset_search_entry.focus_set()
            except Exception:
                pass
            return "break"
        return None

    def _on_slash_shortcut(self, event=None):
        if self._in_text_input():
            return None
        if self.nav_key == "presets":
            try:
                self.preset_search_entry.focus_set()
            except Exception:
                pass
            return "break"
        return None

    # ============================================================
    # PRESETS - workspace
    # ============================================================
    def _build_presets_view(self, view):
        view.grid_columnconfigure(0, weight=1)
        view.grid_rowconfigure(2, weight=1)

        bar = ctk.CTkFrame(view, fg_color=PANEL_ALT, corner_radius=12,
                           border_width=1, border_color=BORDER)
        bar.grid(row=0, column=0, sticky="ew", padx=18, pady=(4, 6))
        bar.grid_columnconfigure(0, weight=1)

        chips = ctk.CTkFrame(bar, fg_color="transparent")
        chips.grid(row=0, column=0, sticky="w", padx=10, pady=(8, 2))
        self.chip_frame = chips
        self.chip_widgets = {}

        ctk.CTkCheckBox(chips, text="Recent", variable=self.preset_recents_only,
                        command=self._on_preset_filter, font=("Segoe UI", 8),
                        text_color=TEXT, fg_color=ACCENT, hover_color=HOVER,
                        border_color=BORDER, checkbox_width=16,
                        checkbox_height=16).pack(side="right", padx=6)
        ctk.CTkCheckBox(chips, text="\u2605 Favorites", variable=self.preset_favorites_only,
                        command=self._on_preset_filter, font=("Segoe UI", 8),
                        text_color=TEXT, fg_color=ACCENT, hover_color=HOVER,
                        border_color=BORDER, checkbox_width=16,
                        checkbox_height=16).pack(side="right", padx=6)

        controls = ctk.CTkFrame(bar, fg_color="transparent")
        controls.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))
        ctk.CTkLabel(controls, text="Difficulty", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(0, 4))
        self.preset_diff_var = ctk.StringVar(value="Any")
        ctk.CTkOptionMenu(controls, variable=self.preset_diff_var, values=["Any"] + DIFFICULTIES,
                          width=120, height=26, fg_color=PANEL_SOFT, button_color=ACCENT,
                          button_hover_color=HOVER, dropdown_fg_color=PANEL_ALT,
                          command=lambda _: self._on_preset_filter()).pack(side="left", padx=4)
        ctk.CTkSwitch(controls, text="No camera moves", variable=self.preset_no_cam,
                      command=self._on_preset_filter, progress_color=ACCENT,
                      text_color=TEXT, font=FONT_SMALL, width=1).pack(side="left", padx=8)
        ctk.CTkSwitch(controls, text="Show likely broken", variable=self.preset_show_broken,
                      command=self._on_preset_filter, progress_color=ACCENT,
                      text_color=TEXT, font=FONT_SMALL).pack(side="left", padx=8)
        ctk.CTkButton(controls, text="Timing & Instinct cheat-sheet", width=180, height=26,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER, command=self._toggle_cheat_sheet).pack(side="right", padx=4)

        self.preset_related_frame = ctk.CTkFrame(bar, fg_color="transparent")
        self.preset_related_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 8))

        self.preset_detail = ctk.CTkScrollableFrame(view, fg_color=PANEL, corner_radius=12,
                                                   border_width=1, border_color=BORDER)
        self.preset_detail.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 8))
        self.preset_detail.grid_columnconfigure(0, weight=1)

        self.preset_placeholder = ctk.CTkLabel(
            self.preset_detail, text="Select a preset to see its steps, timings and notes.",
            font=FONT, text_color=MUTED)

    def _on_preset_filter(self):
        self.preset_difficulty = None if self.preset_diff_var.get() == "Any" else self.preset_diff_var.get()
        self._refresh_preset_results()

    def _refresh_preset_results(self, force=False):
        if not hasattr(self, "preset_list"):
            return
        query = self.preset_query.get()
        favorites_only = bool(self.preset_favorites_only.get())
        recents_only = bool(self.preset_recents_only.get())
        sig = (query, self.preset_category, self.preset_difficulty,
               bool(self.preset_no_cam.get()), bool(self.preset_show_broken.get()),
               favorites_only, recents_only)
        if not force and sig == self._preset_sig:
            return  # cached frame: switching tabs stays instant
        self._preset_sig = sig
        self.preset_results = self.preset_search_engine.search(
            query, self.preset_category, self.preset_difficulty,
            bool(self.preset_no_cam.get()), bool(self.preset_show_broken.get()))

        if favorites_only:
            favs = {str(v) for v in self.cfg.get("settings", {}).get("preset_favorites", [])}
            self.preset_results = [r for r in self.preset_results if str(r["preset"]["id"]) in favs]
        if recents_only:
            recents = [str(v) for v in self.cfg.get("settings", {}).get("preset_recents", [])]
            order = {v: i for i, v in enumerate(recents)}
            self.preset_results = [r for r in self.preset_results
                                   if str(r["preset"]["id"]) in order]
            self.preset_results.sort(key=lambda r: order[str(r["preset"]["id"])])

        ids = [r["preset"]["id"] for r in self.preset_results]
        if self.selected_preset_id not in ids:
            self.selected_preset_id = ids[0] if ids else None

        total = 89 if self.preset_show_broken.get() else 88
        self.preset_counter.configure(text=f"Showing {len(self.preset_results)} of {total} presets")
        if self.preset_show_broken.get():
            self.preset_legacy_row.grid_remove()
        else:
            self.preset_legacy_row.grid()

        self._refresh_category_chips()
        self._refresh_related_chips()
        self._render_preset_cards()
        self._render_preset_detail()

    def _refresh_category_chips(self):
        counts = self.preset_search_engine.category_counts(
            self.preset_query.get(), self.preset_difficulty,
            bool(self.preset_no_cam.get()), bool(self.preset_show_broken.get()))
        keys = ["All"] + list(CATEGORIES)
        if any(p.get("category") == "U" for p in self.runtime_presets):
            keys.append("U")
        for key in keys:
            display = "All" if key == "All" else ("Mine" if key == "U" else key)
            label = f"{display} {counts.get(key, 0)}"
            if key in self.chip_widgets:
                self.chip_widgets[key].configure(text=label,
                                                fg_color=ACCENT if self.preset_category == (None if key == "All" else key) else PANEL_SOFT)
            else:
                btn = ctk.CTkButton(self.chip_frame, text=label, width=54, height=24,
                                    corner_radius=12, fg_color=PANEL_SOFT,
                                    hover_color=HOVER, text_color=TEXT, font=("Segoe UI", 8),
                                    command=lambda k=key: self._select_category(k))
                btn.pack(side="left", padx=2, pady=2)
                self.chip_widgets[key] = btn

    def _select_category(self, key):
        self.preset_category = None if key == "All" else key
        self._refresh_preset_results()

    def _refresh_related_chips(self):
        for w in self.preset_related_frame.winfo_children():
            w.destroy()
        query = self.preset_query.get()
        if not query or len(self.preset_results) <= 1:
            return
        units = self.preset_search_engine.parse_query(query)
        related = self.preset_search_engine.related_tags(self.preset_results, units)
        if not related:
            return
        ctk.CTkLabel(self.preset_related_frame, text="Narrow it down:",
                     font=("Segoe UI", 8, "bold"), text_color=MUTED).pack(side="left", padx=(0, 4))
        for tag, count in related:
            ctk.CTkButton(self.preset_related_frame, text=f"{tag} \u00b7 {count}", height=22,
                          width=10, corner_radius=11, fg_color=PANEL_SOFT, hover_color=HOVER,
                          text_color=TEXT, font=("Segoe UI", 8),
                          command=lambda t=tag: self._append_tag_to_query(t)).pack(side="left", padx=2)

    def _append_tag_to_query(self, tag):
        q = (self.preset_query.get().strip() + " " + tag).strip()
        self.preset_query.set(q)
        self._refresh_preset_results()

    # ---------- result cards ----------
    def _render_preset_cards(self):
        t = self.preset_list
        t.delete("1.0", "end")
        units = self.preset_search_engine.parse_query(self.preset_query.get())

        if not self.preset_results:
            t.insert("end", "\n  No presets match.\n  Try removing a term or clearing filters.\n",
                     ("meta",))
        else:
            for r in self.preset_results:
                self._insert_preset_entry(t, r["preset"], units)

        t.yview_moveto(0)

    def _insert_preset_entry(self, t, p, units):
        tag = f"p_{p['id']}"
        start = t.index("end-1c")
        selected = p["id"] == self.selected_preset_id

        prefix = "\u25b6 " if selected else ""
        t.insert("end", prefix + f"#{p['id']}  ", (tag, "id"))
        t.insert("end", f"[{p['category']}]  ", (tag, "meta"))
        if p.get("cam"):
            t.insert("end", "CAM  ", (tag, "diff"))
        if p.get("likely_broken"):
            t.insert("end", "BROKEN  ", (tag, "diff"))
        t.insert("end", p["difficulty"] + "\n", (tag, "diff"))

        self._insert_rich(t, p["name"] + "\n", units, (tag, "name"))
        self._insert_rich(t, p["seq"] + "\n", units, (tag, "seq"))

        for tag_text in p.get("tags", [])[:4]:
            extra = ("hl",) if highlight_spans(tag_text, units) else ()
            t.insert("end", tag_text + "  ", (tag, "meta") + extra)
        t.insert("end", "\n", (tag,))
        t.insert("end", "\u2500" * 44 + "\n", ("sep",))

        if selected:
            t.tag_add("selected", start, t.index("end-1c"))
        t.tag_bind(tag, "<Button-1>", lambda e, pid=p["id"]: self._select_preset(pid))
        t.tag_bind(tag, "<Enter>", lambda e: t.configure(cursor="hand2"))
        t.tag_bind(tag, "<Leave>", lambda e: t.configure(cursor="arrow"))

    def _insert_rich(self, t, text, units, base_tags):
        for seg, hit in split_highlight(text, units):
            tags = tuple(base_tags) + (("hl",) if hit else ())
            t.insert("end", seg, tags)

    def _on_preset_list_click(self, event):
        idx = self.preset_list.index(f"@{event.x},{event.y}")
        for tag in self.preset_list.tag_names(idx):
            if tag.startswith("p_"):
                try:
                    self._select_preset(int(tag[2:]))
                except ValueError:
                    pass
                return "break"
        return None

    def _bind_click(self, widget, handler):
        try:
            widget.bind("<Button-1>", handler)
            widget.configure(cursor="hand2")
        except Exception:
            pass
        for child in widget.winfo_children():
            self._bind_click(child, handler)

    def _difficulty_color(self, difficulty):
        return {
            "Very easy": "#7BC98A", "Easy": "#7BC98A",
            "Easy to medium": "#C9C36A", "Normal": "#6FC4C4",
            "Medium": "#D9A441", "Medium-hard": "#D9822B",
            "Hard": "#E0603E", "Unrated": "#9E9893",
        }.get(difficulty, MUTED)

    def _rich_line(self, parent, text, units, bg, font=("Segoe UI", 9),
                   fg=TEXT, height=1, width=30):
        widget = tk.Text(parent, height=height, width=width, wrap="none", bd=0,
                         highlightthickness=0, bg=bg, fg=fg, font=font, cursor="arrow",
                         padx=0, pady=0, takefocus=0)
        widget.tag_configure("hl", background="#4A1620", foreground="#FFE1E1",
                             font=(font[0], font[1], "bold"))
        for seg, hit in split_highlight(text, units):
            widget.insert("end", seg, ("hl",) if hit else ())
        widget.configure(state="disabled")
        return widget

    def _select_preset(self, pid):
        self.selected_preset_id = pid
        recents = self.cfg.setdefault("settings", {}).setdefault("preset_recents", [])
        pid_s = str(pid)
        if pid_s in recents:
            recents.remove(pid_s)
        recents.insert(0, pid_s)
        del recents[12:]
        self._schedule_save()
        self._render_preset_cards()
        self._render_preset_detail()

    # ---------- detail ----------
    def _rebuild_runtime_presets(self):
        users = []
        for i, up in enumerate(self.cfg.get("user_presets", [])):
            if not isinstance(up, dict):
                continue
            users.append({
                "id": 1000 + i,
                "name": str(up.get("name", "My Preset")),
                "category": "U",
                "difficulty": str(up.get("difficulty", "Unrated")),
                "cam": None,
                "tags": list(up.get("tags") or ["User preset"]),
                "seq": str(up.get("seq", "")),
                "note": str(up.get("note", "")),
                "likely_broken": False,
                "extension": None,
                "user": True,
                "macro_steps": list(up.get("steps") or []),
            })
        self.runtime_presets = list(PRESETS) + users
        self.preset_search_engine = PresetSearch(self.runtime_presets)
        self._preset_sig = None

    def _preset_by_id(self, pid):
        for p in self.runtime_presets:
            if p["id"] == pid:
                return p
        return None

    def _stun_source(self, pid):
        return self.stun_sources.get(pid, STUN_SOURCES[0])

    def _toggle_cheat_sheet(self):
        self.cheat_open.set(not self.cheat_open.get())
        self._render_preset_detail()

    def _render_preset_detail(self):
        if not hasattr(self, "preset_detail"):
            return
        for w in self.preset_detail.winfo_children():
            w.destroy()

        if self.cheat_open.get():
            self._render_cheat_sheet()
            return

        if not self.preset_results:
            ctk.CTkLabel(self.preset_detail,
                         text="No presets match the current search.\n"
                              "Clear the search or turn off a filter to see the library.",
                         font=FONT, text_color=MUTED, justify="left").grid(
                row=0, column=0, sticky="w", padx=16, pady=18)
            return

        p = self._preset_by_id(self.selected_preset_id)
        if p is None:
            ctk.CTkLabel(self.preset_detail,
                         text="Select a preset to see its steps, timings and notes.",
                         font=FONT, text_color=MUTED).grid(row=0, column=0, sticky="w", padx=16, pady=18)
            return

        units = self.preset_search_engine.parse_query(self.preset_query.get())
        row = 0

        head = ctk.CTkFrame(self.preset_detail, fg_color="transparent")
        head.grid(row=row, column=0, sticky="ew", padx=16, pady=(14, 2))
        head.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(head, text=f"#{p['id']}", font=("Segoe UI", 11, "bold"),
                     text_color=ACCENT).grid(row=0, column=0, sticky="w")
        self._rich_line(head, p["name"], units, PANEL, font=("Segoe UI", 16, "bold"),
                        height=1, width=58).grid(row=0, column=1, sticky="w", padx=8)
        row += 1

        meta = ctk.CTkFrame(self.preset_detail, fg_color="transparent")
        meta.grid(row=row, column=0, sticky="ew", padx=16, pady=2)
        ctk.CTkLabel(meta, text=p["difficulty"], font=("Segoe UI", 8, "bold"),
                     fg_color=self._difficulty_color(p["difficulty"]), text_color="#0B0C0F",
                     corner_radius=6, padx=7, pady=1).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(meta, text=f"{p['category']} - {CATEGORIES.get(p['category'], 'Your presets')}",
                     font=("Segoe UI", 8), text_color=MUTED).pack(side="left")
        if p.get("likely_broken"):
            ctk.CTkLabel(meta, text="Likely broken - legacy, not recommended",
                         font=("Segoe UI", 8, "bold"), fg_color=DANGER, text_color="white",
                         corner_radius=6, padx=7).pack(side="left", padx=6)
        row += 1

        badges = ctk.CTkFrame(self.preset_detail, fg_color="transparent")
        badges.grid(row=row, column=0, sticky="ew", padx=16, pady=2)
        if not p.get("cam") and not any(t in p.get("tags", []) for t in ("One-shot", "Mobile friendly", "Low ping")):
            badges.grid_remove()
        if p.get("cam"):
            ctk.CTkLabel(badges, text="CAM - " + p["cam"], font=("Segoe UI", 8),
                         fg_color=PANEL_SOFT, text_color=WARN, corner_radius=6,
                         padx=7, pady=1).pack(side="left", padx=(0, 6))
        for tag in ("One-shot", "Mobile friendly", "Low ping"):
            if tag in p.get("tags", []):
                ctk.CTkLabel(badges, text=tag, font=("Segoe UI", 8), fg_color=PANEL_SOFT,
                             text_color=MUTED, corner_radius=6, padx=7, pady=1).pack(side="left", padx=4)
        row += 1

        tags = ctk.CTkFrame(self.preset_detail, fg_color="transparent")
        tags.grid(row=row, column=0, sticky="ew", padx=16, pady=(4, 2))
        for tag in p.get("tags", []):
            matched = bool(highlight_spans(tag, units))
            ctk.CTkLabel(tags, text=tag, font=("Segoe UI", 8),
                         fg_color=ACCENT_DARK if matched else PANEL_SOFT,
                         text_color=TEXT if matched else MUTED, corner_radius=6,
                         padx=6, pady=1).pack(side="left", padx=2, pady=1)
        row += 1

        stun_source = self._stun_source(p["id"])
        if p.get("user"):
            steps = self._macro_steps_as_steps(p.get("macro_steps", []))
            duration = macro_duration_ms(p.get("macro_steps", []))
            unspecified = False
            has_stun = False
            has_cyborg = False
        else:
            steps = parse_steps(p["seq"])
            duration, unspecified = estimate_duration(steps, stun_source)
            has_stun = any(st["kind"] == "stun" for st in steps)
            has_cyborg = any(st.get("move") == "Cyborg V3" or st["raw"].lower().startswith("cyborg")
                             for st in steps)

        info = ctk.CTkLabel(
            self.preset_detail,
            text=f"{len(steps)} steps  \u00b7  estimated duration \u2248 {duration / 1000.0:.1f} s"
                 f"{'  (+ unspecified holds)' if unspecified else ''}  \u00b7  "
                 f"{'needs camera / aim changes' if p.get('cam') else 'no camera moves'}",
            font=("Segoe UI", 8), text_color=MUTED, anchor="w", justify="left")
        info.grid(row=row, column=0, sticky="w", padx=16, pady=(4, 6))
        row += 1

        actions = ctk.CTkFrame(self.preset_detail, fg_color="transparent")
        actions.grid(row=row, column=0, sticky="ew", padx=16, pady=(0, 8))
        ctk.CTkButton(actions, text="Load into Macro", height=30, width=130,
                      fg_color=ACCENT, hover_color=HOVER,
                      command=lambda: self._load_preset_into_macro(p)).pack(side="left", padx=(0, 6))
        ctk.CTkButton(actions, text="Copy Sequence", height=30, width=120,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER,
                      command=lambda: self._copy_preset_sequence(p)).pack(side="left", padx=6)
        ctk.CTkButton(actions, text="Run Now", height=30, width=90,
                      fg_color=ACCENT_DARK, hover_color=HOVER, border_width=1,
                      border_color="#5A1D24",
                      command=lambda: self._run_preset(p)).pack(side="left", padx=6)

        favorites = {str(v) for v in self.cfg.get("settings", {}).get("preset_favorites", [])}
        is_fav = str(p["id"]) in favorites
        ctk.CTkButton(actions, text="\u2605" if is_fav else "\u2606", width=36, height=30,
                      fg_color=PANEL_SOFT, hover_color=HOVER, text_color=WARN,
                      command=lambda: self._toggle_favorite(p["id"])).pack(side="left", padx=6)
        if p.get("user"):
            ctk.CTkButton(actions, text="Delete Preset", width=104, height=30,
                          fg_color=ACCENT_DARK, hover_color=HOVER, border_width=1,
                          border_color="#5A1D24",
                          command=lambda: self._delete_user_preset(p)).pack(side="left", padx=6)
        row += 1

        if has_stun:
            stun_row = ctk.CTkFrame(self.preset_detail, fg_color="transparent")
            stun_row.grid(row=row, column=0, sticky="ew", padx=16, pady=(0, 6))
            ctk.CTkLabel(stun_row, text="Stun source:", font=FONT_SMALL,
                         text_color=MUTED).pack(side="left", padx=(0, 6))
            var = ctk.StringVar(value=stun_source)
            ctk.CTkOptionMenu(stun_row, variable=var, values=STUN_SOURCES, width=240,
                              height=26, fg_color=PANEL_SOFT, button_color=ACCENT,
                              button_hover_color=HOVER, dropdown_fg_color=PANEL_ALT,
                              command=lambda v, pid=p["id"]: self._set_stun_source(pid, v)).pack(side="left")
            row += 1

        if has_cyborg:
            ctk.CTkLabel(self.preset_detail,
                         text="Cyborg V3 lasts ~6.5 s - finish the window in time.",
                         font=("Segoe UI", 8, "bold"), text_color=WARN).grid(
                row=row, column=0, sticky="w", padx=16, pady=(0, 4))
            row += 1

        # step table
        table = ctk.CTkFrame(self.preset_detail, fg_color=PANEL_ALT, corner_radius=10,
                             border_width=1, border_color=BORDER)
        table.grid(row=row, column=0, sticky="ew", padx=16, pady=(4, 8))
        table.grid_columnconfigure(2, weight=1)
        for c, t in enumerate(["#", "Slot", "Move", "Wait after"]):
            ctk.CTkLabel(table, text=t, font=("Segoe UI", 8, "bold"),
                         text_color=MUTED).grid(row=0, column=c, sticky="w", padx=8, pady=(6, 2))
        for i, st in enumerate(steps, 1):
            slot = st.get("slot") or "-"
            slot_lbl = ctk.CTkLabel(table, text=slot, width=22, height=18,
                                   fg_color=PANEL if slot != "-" else "transparent",
                                   corner_radius=4, font=("Segoe UI", 8, "bold"),
                                   text_color=TEXT if slot != "-" else MUTED)
            slot_lbl.grid(row=i, column=1, padx=6, sticky="w")
            ctk.CTkLabel(table, text=str(i), font=("Segoe UI", 8),
                         text_color=MUTED).grid(row=i, column=0, padx=(8, 2), sticky="w")
            move = display_move(st)
            inp = display_input(st)
            text = move + (f"  [{inp}]" if inp else "")
            self._rich_line(table, text, units, PANEL_ALT, font=("Segoe UI", 9),
                            height=1, width=34).grid(row=i, column=2, sticky="w", padx=6, pady=1)
            ctk.CTkLabel(table, text=display_wait(st), font=("Segoe UI", 8),
                         text_color=MUTED).grid(row=i, column=3, sticky="w", padx=8)
            if st.get("kind") == "stun":
                ctk.CTkLabel(table, text=f"using {stun_source}", font=("Segoe UI", 7),
                             text_color=WARN).grid(row=i, column=3, sticky="e", padx=8)
        row += 1

        if p.get("note"):
            note = ctk.CTkFrame(self.preset_detail, fg_color=PANEL_ALT, corner_radius=10,
                               border_width=1, border_color=BORDER)
            note.grid(row=row, column=0, sticky="ew", padx=16, pady=(0, 8))
            ctk.CTkLabel(note, text="Notes", font=("Segoe UI", 8, "bold"),
                         text_color=MUTED).pack(anchor="w", padx=10, pady=(6, 0))
            ctk.CTkLabel(note, text=p["note"], font=("Segoe UI", 8), text_color=MUTED,
                         wraplength=640, justify="left").pack(anchor="w", padx=10, pady=(2, 8))
            row += 1

        if p.get("extension"):
            ext = ctk.CTkFrame(self.preset_detail, fg_color=PANEL_ALT, corner_radius=10,
                              border_width=1, border_color=BORDER)
            ext.grid(row=row, column=0, sticky="ew", padx=16, pady=(0, 8))
            ctk.CTkLabel(ext, text="Optional extension", font=("Segoe UI", 8, "bold"),
                         text_color=WARN).pack(anchor="w", padx=10, pady=(6, 0))
            ctk.CTkLabel(ext, text=p["extension"]["seq"] + "\n" + p["extension"].get("note", ""),
                         font=("Segoe UI", 8), text_color=MUTED, wraplength=640,
                         justify="left").pack(anchor="w", padx=10, pady=(2, 8))

    def _set_stun_source(self, pid, value):
        self.stun_sources[pid] = value
        self._render_preset_detail()

    def _macro_steps_as_steps(self, macro_steps):
        out = []
        for st in macro_steps:
            key = str(st.get("key", ""))
            hold = max(0, safe_int(st.get("hold_ms", 0)))
            wait = max(0, safe_int(st.get("delay_after_ms", 0)))
            if key:
                out.append({"kind": "move", "slot": None, "move": key.upper(),
                            "key": key, "input": "hold" if hold else "tap",
                            "hold_ms": hold, "wait_ms": wait, "repeat": 1,
                            "spacing_ms": 0, "raw": key})
            else:
                out.append({"kind": "wait", "slot": None, "move": "Wait",
                            "key": "", "input": "tap", "hold_ms": 0,
                            "wait_ms": wait, "repeat": 1, "spacing_ms": 0, "raw": ""})
        return out

    def _macro_seq(self, steps):
        parts = []
        for st in steps:
            key = str(st.get("key", "")).strip()
            if not key:
                parts.append(f"wait {safe_int(st.get('delay_after_ms'))}")
                continue
            hold = safe_int(st.get("hold_ms"))
            delay = safe_int(st.get("delay_after_ms"))
            token = key.upper() + (f"(h{hold})" if hold else "")
            if delay:
                token += f" {delay}"
            parts.append(token)
        return " \u2192 ".join(parts)

    def _toggle_favorite(self, pid):
        favs = self.cfg.setdefault("settings", {}).setdefault("preset_favorites", [])
        pid_s = str(pid)
        if pid_s in favs:
            favs.remove(pid_s)
            self._toast("Removed from favorites")
        else:
            favs.append(pid_s)
            self._toast("Added to favorites")
        self._schedule_save()
        self._refresh_preset_results(force=True)

    def _delete_user_preset(self, p):
        idx = p["id"] - 1000
        presets = self.cfg.get("user_presets", [])
        if not (0 <= idx < len(presets)):
            return
        if not messagebox.askokcancel("Delete preset", f"Delete '{p['name']}'?", parent=self):
            return
        presets.pop(idx)
        self._schedule_save()
        self._rebuild_runtime_presets()
        self._refresh_preset_results(force=True)
        self._toast("Preset deleted")

    def save_macro_as_preset(self):
        m = self.current_macro()
        if not m:
            self._toast("Select a macro first", WARN)
            return
        self._apply_steps(log=False, rerender=False)
        steps = copy.deepcopy(m.get("steps", []))
        if not steps:
            self._toast("Nothing to save", WARN)
            return
        from tkinter import simpledialog
        name = simpledialog.askstring("Save as preset", "Preset name:",
                                      initialvalue=m.get("name", "My Preset"), parent=self)
        if not name:
            return
        self.cfg.setdefault("user_presets", []).append({
            "name": name.strip() or "My Preset",
            "steps": steps,
            "seq": self._macro_seq(steps),
            "tags": ["User preset"],
            "difficulty": "Unrated",
            "note": f"Saved from macro '{m.get('name', '')}'.",
        })
        self._schedule_save()
        self._rebuild_runtime_presets()
        self._refresh_preset_results(force=True)
        self._toast("Preset saved")

    def export_presets(self):
        presets = self.cfg.get("user_presets", [])
        if not presets:
            self._toast("No user presets to export", WARN)
            return
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                           filetypes=[("JSON", "*.json")],
                                           initialfile="gorianne_presets.json")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(presets, f, indent=2)
            self._toast("Presets exported")
        except Exception as e:
            self.log(f"Export failed: {e}")

    def import_presets(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            items = data if isinstance(data, list) else data.get("user_presets", [])
            added = 0
            for item in items:
                if isinstance(item, dict) and isinstance(item.get("steps"), list):
                    self.cfg.setdefault("user_presets", []).append(item)
                    added += 1
            self._schedule_save()
            self._rebuild_runtime_presets()
            self._refresh_preset_results(force=True)
            self._toast(f"Imported {added} preset(s)")
        except Exception as e:
            self.log(f"Preset import failed: {e}")

    def _preset_macro(self, p):
        if p.get("user"):
            return {
                "name": f"Preset #{p['id']} - {p['name']}"[:64],
                "enabled": True,
                "trigger": {"type": "keyboard", "key": self._next_free_trigger()},
                "suppress": False,
                "mode": "Run Once",
                "steps": copy.deepcopy(p.get("macro_steps", [])),
            }
        stun = self._stun_source(p["id"])
        steps = steps_to_macro_steps(parse_steps(p["seq"]), stun)
        return {
            "name": f"Preset #{p['id']} - {p['name']}"[:64],
            "enabled": True,
            "trigger": {"type": "keyboard", "key": self._next_free_trigger()},
            "suppress": False,
            "mode": "Run Once",
            "steps": steps,
        }

    def _next_free_trigger(self):
        used = {norm_key(m.get("trigger", {}).get("key", "")) for m in self.current_macros()}
        for k in ["f6", "f7", "f8", "f9", "f11", "r", "t", "g", "h", "j", "k", "l"]:
            if k not in used:
                return k
        return "f6"

    def _load_preset_into_macro(self, p):
        m = self._preset_macro(p)
        self.current_macros().append(m)
        self.sel_macro = len(self.current_macros()) - 1
        self.sel_steps.clear()
        self.undo.clear()
        self.redo.clear()
        self._schedule_save()
        self._refresh_macros()
        self._schedule_hooks()
        self._show_view("combos")
        self.log(f"Preset #{p['id']} loaded into the macro - review and run from Combos.")

    def _copy_preset_sequence(self, p):
        if p.get("user"):
            lines = [f"#{p['id']} - {p['name']}"]
            for st in p.get("macro_steps", []):
                lines.append(f"{st.get('key') or '-'} | hold {safe_int(st.get('hold_ms'))} | "
                             f"wait {safe_int(st.get('delay_after_ms'))}")
            if p.get("note"):
                lines.append("Notes: " + p["note"])
            try:
                self.clipboard_clear()
                self.clipboard_append("\n".join(lines))
                self._toast("Sequence copied")
            except Exception as e:
                self.log(f"Copy failed: {e}")
            return

        stun = self._stun_source(p["id"])
        steps = parse_steps(p["seq"])
        lines = [f"#{p['id']} - {p['name']}",
                 ", ".join(f"{s.get('slot') or '-'} | {display_move(s)} | {display_input(s) or 'tap'} | "
                           f"{display_wait(s)}" for s in steps)]
        if p.get("note"):
            lines.append("Notes: " + p["note"])
        if any(s["kind"] == "stun" for s in steps):
            lines.append("Stun source: " + stun)
        text = "\n".join(lines)
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.log("Sequence copied to clipboard.")
            self._toast("Sequence copied")
        except Exception as e:
            self.log(f"Copy failed: {e}")

    def _run_preset(self, p):
        if self.engine.paused:
            messagebox.showwarning("Macro paused", "Resume the macro engine (F10) before running.", parent=self)
            return
        if p.get("cam"):
            if not messagebox.askokcancel(
                    "Manual camera needed",
                    "This preset needs manual camera/aim changes:\n\n" + p["cam"] +
                    "\n\nRun it anyway? You must handle the camera prompts yourself.",
                    parent=self):
                return
        elif not messagebox.askokcancel("Run preset", f"Run #{p['id']} {p['name']} now?", parent=self):
            return
        self.engine.test_fire(self._preset_macro(p))

    # ---------- cheat-sheet ----------
    def _render_cheat_sheet(self):
        parent = self.preset_detail
        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 4))
        ctk.CTkLabel(top, text="Timing & Instinct cheat-sheet",
                     font=("Segoe UI", 15, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkButton(top, text="Back", width=60, height=26, fg_color=PANEL_SOFT,
                      hover_color="#2A2F3A", command=self._toggle_cheat_sheet).pack(side="right")

        box = ctk.CTkTextbox(parent, font=("Segoe UI", 9), fg_color=PANEL_ALT,
                            text_color=TEXT, border_width=0, wrap="word")
        box.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 12))
        parent.grid_rowconfigure(1, weight=1)
        box.insert("1.0", CHEAT_SHEET_TEXT)
        box.configure(state="disabled")

    # ============================================================
    # BOUNTY
    # ============================================================
    def _build_bounty_secondary(self):
        frame = self._add_secondary("bounty")
        card = ctk.CTkFrame(frame, fg_color=PANEL_ALT, corner_radius=10,
                           border_width=1, border_color=BORDER)
        card.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        ctk.CTkLabel(card, text="SESSION", font=("Segoe UI", 8, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=12, pady=(10, 2))
        self.side_bounty_total = ctk.CTkLabel(card, text="+0", font=("Segoe UI", 22, "bold"),
                                             text_color=TEXT)
        self.side_bounty_total.pack(anchor="w", padx=12)
        self.side_bounty_last = ctk.CTkLabel(card, text="Last: -", font=FONT_SMALL,
                                            text_color=MUTED)
        self.side_bounty_last.pack(anchor="w", padx=12)
        self.side_bounty_conf = ctk.CTkLabel(card, text="Confidence: -", font=FONT_SMALL,
                                            text_color=MUTED)
        self.side_bounty_conf.pack(anchor="w", padx=12, pady=(0, 10))
        self.side_region = ctk.CTkLabel(frame, text="Region: not set", font=FONT_SMALL,
                                       text_color=MUTED, wraplength=250, justify="left")
        self.side_region.grid(row=1, column=0, sticky="w", padx=16, pady=4)

    def _build_bounty_view(self, view):
        view.grid_columnconfigure(0, weight=1)
        view.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(view, fg_color=PANEL_ALT, corner_radius=12,
                           border_width=1, border_color=BORDER)
        head.grid(row=0, column=0, sticky="ew", padx=18, pady=(4, 8))
        ctk.CTkLabel(head, text="Bounty OCR", font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(head, text="Optional - no overhead while disabled. Controls are in Settings.",
                     font=FONT_SMALL, text_color=MUTED).pack(anchor="w", padx=16, pady=(0, 12))

        body = ctk.CTkScrollableFrame(view, fg_color=PANEL, corner_radius=12,
                                     border_width=1, border_color=BORDER)
        body.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 10))
        body.grid_columnconfigure(0, weight=1)

        region_card = ctk.CTkFrame(body, fg_color=PANEL_ALT, corner_radius=10,
                                  border_width=1, border_color=BORDER)
        region_card.grid(row=0, column=0, sticky="ew", padx=10, pady=8)
        ctk.CTkLabel(region_card, text="CAPTURE REGION", font=("Segoe UI", 8, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=12, pady=(10, 2))
        self.region_lbl = ctk.CTkLabel(region_card, text="Region: not set", font=FONT_SMALL,
                                      text_color=TEXT)
        self.region_lbl.pack(anchor="w", padx=12)
        btns = ctk.CTkFrame(region_card, fg_color="transparent")
        btns.pack(anchor="w", padx=10, pady=(4, 10))
        ctk.CTkButton(btns, text="Select Region", width=110, height=28, command=self.select_region,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Scan Now", width=90, height=28, command=self.scan_now,
                      fg_color=ACCENT, hover_color=HOVER).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Reset Total", width=100, height=28, command=self.reset_bounty,
                      fg_color=ACCENT_DARK, hover_color=HOVER, border_width=1,
                      border_color="#5A1D24").pack(side="left", padx=2)

        stats = ctk.CTkFrame(body, fg_color=PANEL_ALT, corner_radius=10,
                            border_width=1, border_color=BORDER)
        stats.grid(row=1, column=0, sticky="ew", padx=10, pady=8)
        self.total_lbl = ctk.CTkLabel(stats, text="Session Bounty Total: +0",
                                     font=("Segoe UI", 20, "bold"), text_color=TEXT)
        self.total_lbl.pack(anchor="w", padx=14, pady=(12, 2))
        self.last_lbl = ctk.CTkLabel(stats, text="Last: - | Confidence: 0.00",
                                    font=FONT_SMALL, text_color=MUTED)
        self.last_lbl.pack(anchor="w", padx=14)
        self.kd_lbl = ctk.CTkLabel(stats, text="Gains: 0  Losses: 0  K/D: 0.00",
                                  font=FONT_SMALL, text_color=MUTED)
        self.kd_lbl.pack(anchor="w", padx=14, pady=(0, 12))

        self.bounty_canvas = tk.Canvas(body, height=120, bg=PANEL_ALT, highlightthickness=0)
        self.bounty_canvas.grid(row=2, column=0, sticky="ew", padx=10, pady=8)
        self.bounty_canvas.bind("<Configure>", lambda e: self._draw_bounty_spark())

        self.ocr_status = ctk.CTkLabel(body, text="Status: disabled", font=FONT_SMALL,
                                      text_color=MUTED, wraplength=700, justify="left")
        self.ocr_status.grid(row=3, column=0, sticky="w", padx=16, pady=4)

    def _draw_bounty_spark(self):
        c = getattr(self, "bounty_canvas", None)
        if c is None:
            return
        c.delete("all")
        w = max(200, c.winfo_width())
        h = max(60, c.winfo_height())
        c.create_rectangle(0, 0, w, h, fill=PANEL_ALT, outline="")
        vals = list(self.bounty_history)
        if len(vals) < 2:
            c.create_text(w / 2, h / 2, text="Bounty trend appears after a few scans",
                          fill=MUTED, font=("Segoe UI", 8))
            return
        lo, hi = min(vals), max(vals)
        if hi == lo:
            hi = lo + 1
        pad = 10
        points = []
        for i, v in enumerate(vals):
            x = pad + i * (w - 2 * pad) / max(1, len(vals) - 1)
            y = h - pad - (v - lo) * (h - 2 * pad) / (hi - lo)
            points.extend([x, y])
        c.create_line(*points, fill=ACCENT, width=2, smooth=True)
        c.create_text(pad, 4, anchor="nw", text=f"{hi:+d}", fill=MUTED, font=("Segoe UI", 7))
        c.create_text(pad, h - 4, anchor="sw", text=f"{lo:+d}", fill=MUTED, font=("Segoe UI", 7))
        c.create_text(w - pad, 4, anchor="ne", text=f"now {vals[-1]:+d}", fill=TEXT,
                      font=("Segoe UI", 8, "bold"))

    # ============================================================
    # SETTINGS
    # ============================================================
    def _build_settings_secondary(self):
        frame = self._add_secondary("settings")
        card = ctk.CTkFrame(frame, fg_color=PANEL_ALT, corner_radius=10,
                           border_width=1, border_color=BORDER)
        card.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        ctk.CTkLabel(card, text="CONFIG", font=("Segoe UI", 8, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=12, pady=(10, 2))
        ctk.CTkLabel(card, text="Portable macros.json\nnext to the exe.",
                     font=FONT_SMALL, text_color=TEXT, justify="left").pack(anchor="w", padx=12)
        ctk.CTkLabel(card, text=config_path(), font=("Segoe UI", 7), text_color=MUTED,
                     wraplength=245, justify="left").pack(anchor="w", padx=12, pady=(2, 10))
        ctk.CTkLabel(frame, text=f"{APP_NAME}\nv{APP_VERSION}",
                     font=FONT_SMALL, text_color=MUTED, justify="left").grid(
            row=1, column=0, sticky="w", padx=16, pady=4)

    def _section(self, parent, row, title):
        card = ctk.CTkFrame(parent, fg_color=PANEL_ALT, corner_radius=10,
                            border_width=1, border_color=BORDER)
        card.grid(row=row, column=0, sticky="ew", padx=10, pady=6)
        ctk.CTkLabel(card, text=title, font=("Segoe UI", 8, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=12, pady=(10, 2))
        return card

    def _build_settings_view(self, view):
        view.grid_columnconfigure(0, weight=1)
        view.grid_rowconfigure(0, weight=1)
        body = ctk.CTkScrollableFrame(view, fg_color=PANEL, corner_radius=12,
                                     border_width=1, border_color=BORDER)
        body.grid(row=0, column=0, sticky="nsew", padx=18, pady=4)
        body.grid_columnconfigure(0, weight=1)

        # speed
        card = self._section(body, 0, "SPEED & TIMING")
        self.mult_lbl = ctk.CTkLabel(card, text="Delay multiplier: 1.00x", font=FONT, text_color=MUTED)
        self.mult_lbl.pack(anchor="w", padx=12)
        self.mult_slider = ctk.CTkSlider(card, from_=0.5, to=2.0, number_of_steps=30,
                                        command=self.on_mult, button_color=ACCENT,
                                        button_hover_color=HOVER, progress_color=ACCENT,
                                        fg_color="#2A2E38")
        self.mult_slider.pack(fill="x", padx=12, pady=(0, 6))
        timing = ctk.CTkFrame(card, fg_color="transparent")
        timing.pack(fill="x", padx=12, pady=(0, 10))
        ctk.CTkLabel(timing, text="Cooldown (ms)", font=FONT_SMALL, text_color=MUTED).pack(side="left")
        self.cd_var = ctk.StringVar(value="120")
        ctk.CTkEntry(timing, textvariable=self.cd_var, width=64, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=4)
        ctk.CTkLabel(timing, text="Min tap hold", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(10, 2))
        self.hold_var = ctk.StringVar(value="1")
        ctk.CTkEntry(timing, textvariable=self.hold_var, width=54, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=4)
        ctk.CTkLabel(timing, text="Debounce (ms)", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(10, 2))
        self.debounce_var = ctk.StringVar(value="60")
        ctk.CTkEntry(timing, textvariable=self.debounce_var, width=54, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=4)
        ctk.CTkLabel(timing, text="Stuck (s)", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(8, 2))
        self.stuck_var = ctk.StringVar(value="20")
        ctk.CTkEntry(timing, textvariable=self.stuck_var, width=48, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=4)
        ctk.CTkButton(timing, text="Apply", width=58, height=26, command=self.apply_timing,
                      fg_color=ACCENT, hover_color=HOVER).pack(side="left", padx=6)
        self.burst_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(card, text="Zero-gap = simultaneous burst", variable=self.burst_var,
                        command=self.on_burst, font=FONT_SMALL, text_color=TEXT,
                        fg_color=ACCENT, hover_color=HOVER, border_color=BORDER).pack(
            anchor="w", padx=12, pady=(0, 10))

        # safety
        card = self._section(body, 1, "SAFETY")
        self.guard_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(card, text="Only when Roblox is active (recommended)",
                        variable=self.guard_var, command=self.on_guard, font=FONT,
                        text_color=TEXT, fg_color=ACCENT, hover_color=HOVER,
                        border_color=BORDER).pack(anchor="w", padx=12, pady=2)
        Tooltip(card.winfo_children()[-1], "Blocks triggers and combos unless the Roblox window is focused.")
        self.chat_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(card, text="Auto-pause on / Enter Esc", variable=self.chat_var,
                        command=self.on_chat, font=FONT, text_color=TEXT, fg_color=ACCENT,
                        hover_color=HOVER, border_color=BORDER).pack(anchor="w", padx=12, pady=(2, 4))
        ctk.CTkButton(card, text="Reassign conflicting triggers", height=26,
                      command=self.fix_trigger_conflicts, fg_color=PANEL_SOFT,
                      hover_color="#2A2F3A", border_width=1, border_color=BORDER).pack(
            anchor="w", padx=12, pady=(2, 10))

        # appearance
        card = self._section(body, 2, "APPEARANCE")
        self.transitions_var = tk.BooleanVar(value=True)
        ctk.CTkSwitch(card, text="Smooth tab transitions", variable=self.transitions_var,
                      command=self.on_transitions, progress_color=ACCENT, text_color=TEXT,
                      font=FONT).pack(anchor="w", padx=12, pady=(2, 4))
        self.topmost_var = tk.BooleanVar(value=False)
        ctk.CTkSwitch(card, text="Always on top (macro overlay)", variable=self.topmost_var,
                      command=self.on_topmost, progress_color=ACCENT, text_color=TEXT,
                      font=FONT).pack(anchor="w", padx=12, pady=(2, 10))

        # bounty
        card = self._section(body, 3, "BOUNTY OCR")
        self.ocr_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(card, text="Enable Bounty OCR", variable=self.ocr_var,
                        command=self.on_ocr, font=FONT, text_color=TEXT, fg_color=ACCENT,
                        hover_color=HOVER, border_color=BORDER).pack(anchor="w", padx=12, pady=2)
        brow = ctk.CTkFrame(card, fg_color="transparent")
        brow.pack(fill="x", padx=12, pady=(2, 4))
        ctk.CTkLabel(brow, text="Mode", font=FONT_SMALL, text_color=MUTED).pack(side="left")
        self.bmode = ctk.StringVar(value="Manual")
        ctk.CTkOptionMenu(brow, variable=self.bmode, values=["Manual", "Post-combo", "Interval"],
                          width=118, height=26, fg_color=PANEL_SOFT, button_color=ACCENT,
                          button_hover_color=HOVER, dropdown_fg_color=PANEL_ALT,
                          command=lambda _: self.on_bounty_mode()).pack(side="left", padx=4)
        ctk.CTkLabel(brow, text="Interval ms", font=FONT_SMALL, text_color=MUTED).pack(side="left", padx=(8, 2))
        self.binterval = ctk.StringVar(value="3000")
        ctk.CTkEntry(brow, textvariable=self.binterval, width=74, height=26,
                     fg_color=PANEL_SOFT, border_color=BORDER).pack(side="left", padx=4)
        ctk.CTkButton(brow, text="Apply", width=56, height=26, command=self.apply_bounty,
                      fg_color=PANEL_SOFT, hover_color="#2A2F3A", border_width=1,
                      border_color=BORDER).pack(side="left", padx=4)
        self.conf_lbl = ctk.CTkLabel(card, text="Confidence threshold: 0.60", font=FONT_SMALL,
                                    text_color=MUTED)
        self.conf_lbl.pack(anchor="w", padx=12)
        self.conf_slider = ctk.CTkSlider(card, from_=0.0, to=1.0, number_of_steps=100,
                                        command=self.on_conf, button_color=ACCENT,
                                        button_hover_color=HOVER, progress_color=ACCENT,
                                        fg_color="#2A2E38")
        self.conf_slider.pack(fill="x", padx=12, pady=(0, 10))

        # maintenance
        card = self._section(body, 4, "MAINTENANCE")
        mr = ctk.CTkFrame(card, fg_color="transparent")
        mr.pack(anchor="w", padx=10, pady=2)
        for txt, cmd in [("Reload Hooks", self.reload_hooks), ("Release Keys", self.engine.watchdog),
                         ("Save Config", self.save_config)]:
            ctk.CTkButton(mr, text=txt, width=100, height=26, command=cmd, fg_color=PANEL_SOFT,
                          hover_color="#2A2F3A", border_width=1, border_color=BORDER).pack(side="left", padx=3)
        mr2 = ctk.CTkFrame(card, fg_color="transparent")
        mr2.pack(anchor="w", padx=10, pady=2)
        for txt, cmd in [("Export Macro JSON", self.export_macro), ("Import Macro JSON", self.import_macro),
                         ("Backup Config", self.backup_config), ("Restore Config", self.restore_config)]:
            ctk.CTkButton(mr2, text=txt, width=118, height=26, command=cmd, fg_color=PANEL_SOFT,
                          hover_color="#2A2F3A", border_width=1, border_color=BORDER).pack(side="left", padx=3)
        mr3 = ctk.CTkFrame(card, fg_color="transparent")
        mr3.pack(anchor="w", padx=10, pady=2)
        for txt, cmd in [("Copy Debug Info", self.copy_debug_info),
                         ("Open Config Folder", self.open_config_folder),
                         ("Export Presets", self.export_presets),
                         ("Import Presets", self.import_presets),
                         ("Reset Settings", self.reset_settings)]:
            ctk.CTkButton(mr3, text=txt, width=128, height=26, command=cmd, fg_color=PANEL_SOFT,
                          hover_color="#2A2F3A", border_width=1, border_color=BORDER).pack(side="left", padx=3)
        self.admin_lbl = ctk.CTkLabel(card, text="", font=FONT_SMALL, text_color=MUTED)
        self.admin_lbl.pack(anchor="w", padx=12, pady=(4, 2))
        if sys.platform == "win32" and not is_admin():
            ctk.CTkButton(card, text="Restart as Administrator",
                          command=self.restart_admin, fg_color=ACCENT, hover_color=HOVER).pack(
                anchor="w", padx=12, pady=(4, 10))
        ctk.CTkLabel(card, text=f"Config: {config_path()}", font=("Segoe UI", 7),
                     text_color=MUTED, wraplength=700, justify="left").pack(
            anchor="w", padx=12, pady=(0, 10))

    # ============================================================
    # HELP
    # ============================================================
    def _build_help_view(self, view):
        view.grid_columnconfigure(0, weight=1)
        view.grid_rowconfigure(0, weight=1)
        card = ctk.CTkFrame(view, fg_color=PANEL, corner_radius=12,
                            border_width=1, border_color=BORDER)
        card.grid(row=0, column=0, sticky="nsew", padx=18, pady=4)
        box = ctk.CTkTextbox(card, font=("Segoe UI", 10), fg_color=PANEL,
                            text_color=TEXT, border_width=0, wrap="word")
        box.pack(fill="both", expand=True, padx=12, pady=12)
        box.insert("1.0", HELP_TEXT)
        box.configure(state="disabled")

    # ============================================================
    # ABOUT
    # ============================================================
    def _build_about_secondary(self):
        frame = self._add_secondary("about")
        card = ctk.CTkFrame(frame, fg_color=PANEL_ALT, corner_radius=10,
                           border_width=1, border_color=BORDER)
        card.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        ctk.CTkLabel(card, text="VERSION", font=("Segoe UI", 8, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=12, pady=(10, 2))
        ctk.CTkLabel(card, text="v" + APP_VERSION, font=("Segoe UI", 20, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=12)
        ctk.CTkLabel(card, text="Check the About tab for links.", font=FONT_SMALL,
                     text_color=MUTED).pack(anchor="w", padx=12, pady=(0, 10))

    def _build_about_view(self, view):
        view.grid_columnconfigure(0, weight=1)
        view.grid_rowconfigure(0, weight=1)
        host = ctk.CTkFrame(view, fg_color="transparent")
        host.grid(row=0, column=0, sticky="nsew", padx=18, pady=4)
        host.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(host, fg_color=PANEL_ALT, corner_radius=14,
                            border_width=1, border_color=BORDER)
        card.grid(row=0, column=0, sticky="ew", pady=(10, 8), padx=4)
        avatar = self._avatar(84)
        if avatar is not None:
            ctk.CTkLabel(card, text="", image=avatar, width=84, height=84).pack(pady=(22, 6))
        else:
            ctk.CTkLabel(card, text="G", font=("Segoe UI", 40, "bold"), text_color=ACCENT,
                         width=80, height=80).pack(pady=(22, 6))
        ctk.CTkLabel(card, text=APP_NAME, font=("Segoe UI", 20, "bold"),
                     text_color=TEXT).pack(pady=(0, 2))
        ctk.CTkLabel(card, text="v" + APP_VERSION, font=FONT_SMALL, text_color=MUTED).pack()
        ctk.CTkLabel(card, text="\u2014 Gorianne", font=("Segoe Script", 16, "italic"),
                     text_color=ACCENT).pack(pady=(4, 0))
        ctk.CTkLabel(card, text=ABOUT_TEXT, font=("Segoe UI", 11), text_color=TEXT,
                     justify="center").pack(pady=(12, 16))

        links = ctk.CTkFrame(host, fg_color=PANEL, corner_radius=12,
                            border_width=1, border_color=BORDER)
        links.grid(row=1, column=0, sticky="ew", padx=4, pady=4)
        links.grid_columnconfigure(0, weight=1)
        for i, (label, url) in enumerate([("YouTube - @Gorianne", YOUTUBE_URL),
                                         ("Discord - Gorianne", DISCORD_URL)]):
            row = ctk.CTkFrame(links, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", padx=10, pady=4)
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkButton(row, text=label, anchor="w", height=30, fg_color=PANEL_SOFT,
                          hover_color=HOVER, command=lambda u=url: self._open_link(u)).grid(
                row=0, column=0, sticky="ew", padx=(0, 4))
            ctk.CTkButton(row, text="Copy", width=52, height=30, fg_color=PANEL_SOFT,
                          hover_color="#2A2F3A", command=lambda u=url: self._copy_link(u)).grid(
                row=0, column=1)
            ctk.CTkLabel(row, text=url, font=("Segoe UI", 7), text_color=MUTED).grid(
                row=1, column=0, columnspan=2, sticky="w", pady=(2, 0))

        ctk.CTkLabel(host,
                     text="MIT License \u00b7 (c) 2026 Gorianne \u00b7 "
                          "third-party notices in THIRD_PARTY_LICENSES.txt",
                     font=("Segoe UI", 8), text_color=MUTED).grid(
            row=2, column=0, sticky="w", padx=8, pady=(6, 0))

    def _open_link(self, url):
        try:
            webbrowser.open(url)
            self.log(f"Opened: {url}")
        except Exception as e:
            self.log(f"Could not open browser ({e}); link copied instead.")
            self._copy_link(url)

    def _copy_link(self, url):
        try:
            self.clipboard_clear()
            self.clipboard_append(url)
            self.log(f"Copied link: {url}")
        except Exception as e:
            self.log(f"Copy failed: {e}")

    # ============================================================
    # STARTUP / LIFECYCLE
    # ============================================================
    def _startup(self):
        self.log(f"{APP_NAME} v{APP_VERSION} ready. Config: {config_path()}")
        self.engine.start()
        self._update_admin_badge()
        self._poll_guard()
        self._apply_bounty_poll()
        self._autosave_job = self.after(15000, self._autosave_tick)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _autosave_tick(self):
        try:
            if not self.loading and self._dirty:
                self.save_config()
        finally:
            self._autosave_job = self.after(15000, self._autosave_tick)

    def on_close(self):
        try:
            self.cfg.setdefault("settings", {})["window_geometry"] = self.geometry()
        except Exception:
            pass
        try:
            if self.recording:
                self.recording = False
                self.recorder.stop()
        except Exception:
            pass
        for job in (self.poll_job, self._transition_job):
            try:
                if job:
                    self.after_cancel(job)
            except Exception:
                pass
        self.save_config()
        self.engine.stop()
        self.destroy()

    # ============================================================
    # LOG / STATUS
    # ============================================================
    def log(self, msg):
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n"

        def add():
            try:
                self.log_box.insert("end", line)
                self.log_box.see("end")
            except Exception:
                pass
            self._append_log_file(line)
        try:
            self.after(0, add)
        except Exception:
            pass

    def _append_log_file(self, line):
        try:
            path = os.path.join(config_dir(), "gorianne.log")
            if os.path.exists(path) and os.path.getsize(path) > 2 * 1024 * 1024:
                os.replace(path, path + ".old")
            with open(path, "a", encoding="utf-8") as f:
                f.write(line)
        except Exception:
            pass

    def clear_log(self):
        try:
            self.log_box.delete("1.0", "end")
        except Exception:
            pass

    def _toast(self, message, color=None):
        if not hasattr(self, "toast_lbl"):
            return
        try:
            self.toast_lbl.configure(text=message, text_color=color or SUCCESS)
        except Exception:
            return
        job = getattr(self, "_toast_job", None)
        if job:
            try:
                self.after_cancel(job)
            except Exception:
                pass
        self._toast_job = self.after(
            2200, lambda: self.toast_lbl.configure(text="") if hasattr(self, "toast_lbl") else None)

    def set_status(self, s):
        self._engine_status = s

        def do():
            self._update_status_pills()
        try:
            self.after(0, do)
        except Exception:
            pass

    _engine_status = "ACTIVE"

    def _update_status_pills(self):
        try:
            guard_on = self.cfg.get("settings", {}).get("roblox_only", True)
            active = is_roblox_foreground()
            if guard_on and not active:
                text, color = "ROBLOX GUARD", WARN
            elif getattr(self, "_engine_status", "ACTIVE") == "PAUSED":
                text, color = "STANDBY", WARN
            elif getattr(self, "_engine_status", "ACTIVE") == "RUNNING":
                text, color = "RUNNING", ACCENT
            else:
                text, color = "ARMED", SUCCESS
            self.status_pill.configure(text=text, fg_color=color,
                                       text_color="#08110B" if color == SUCCESS else "white")
            self.guard_pill.configure(
                text=("GUARD ON - ROBLOX ACTIVE" if active else "GUARD ON - ROBLOX INACTIVE") if guard_on else "GUARD OFF",
                text_color=SUCCESS if (active or not guard_on) else MUTED)
            if getattr(self, "pause_btn", None) is not None:
                if self.engine.paused:
                    self.pause_btn.configure(text="Resume", fg_color=SUCCESS,
                                             hover_color="#2E9E63", text_color="#07130C")
                else:
                    self.pause_btn.configure(text="Pause", fg_color=WARN,
                                             hover_color="#B66A20", text_color="#111113")
            self._update_telemetry(self.current_macro().get("steps", []) if self.current_macro() else [])
        except Exception:
            pass

    def _update_admin_badge(self):
        if not hasattr(self, "admin_lbl"):
            return
        if is_admin():
            self.admin_lbl.configure(text="Running as administrator.", text_color=SUCCESS)
        else:
            self.admin_lbl.configure(text="Not administrator - input may fail against elevated Roblox.",
                                     text_color=WARN)

    def _poll_guard(self):
        try:
            self._update_status_pills()
        except Exception:
            pass
        self.after(1500, self._poll_guard)

    # ============================================================
    # SAVE / HOOKS
    # ============================================================
    def _schedule_save(self):
        if self.loading:
            return
        self._dirty = True
        if self.save_job:
            self.after_cancel(self.save_job)
        self.save_job = self.after(400, self.save_config)

    def save_config(self):
        if self.save_job:
            try:
                self.after_cancel(self.save_job)
            except Exception:
                pass
            self.save_job = None
        self.cfg_mgr.data = self.cfg
        try:
            self.cfg_mgr.save()
            self._dirty = False
        except Exception as e:
            self.log(f"Save error: {e}")

    def _schedule_hooks(self):
        if self.loading:
            return
        if self.hook_job:
            self.after_cancel(self.hook_job)
        self.hook_job = self.after(250, self._reload_now)

    def _reload_now(self):
        self.hook_job = None
        try:
            self.engine.reload()
        except Exception as e:
            self.log(f"Hook error: {e}")

    def restart_admin(self):
        try:
            if getattr(sys, "frozen", False):
                ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, "", os.getcwd(), 1)
            else:
                target = os.path.abspath(sys.argv[0])
                ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{target}"', os.getcwd(), 1)
            self.destroy()
        except Exception as e:
            self.log(f"Restart as admin failed: {e}")

    # ============================================================
    # RECORDING
    # ============================================================
    def toggle_record(self):
        if not self.recording:
            m = self.current_macro()
            if not m:
                self.log("Select a macro first.")
                return
            self._commit()
            self.recording = True
            self.record_btn.configure(text="Stop Recording", fg_color=DANGER)
            self.log("Recording starts in 0.3s. Do your combo, then press Stop Recording.")

            def start():
                time.sleep(0.3)
                if self.recording:
                    self.recorder.start()
                    self.log("Recording NOW.")
            threading.Thread(target=start, daemon=True).start()
        else:
            self.recording = False
            self.record_btn.configure(text="Record", fg_color=ACCENT)
            steps = self.recorder.stop()
            if steps and steps[-1].get("key") == "mouse:left" and steps[-1].get("hold_ms", 0) < 250:
                steps = steps[:-1]
            m = self.current_macro()
            if not m:
                self.log("No macro selected.")
                return
            if not steps:
                self.log("Nothing recorded. Press Record, wait for 'Recording NOW', then do the combo.")
                return
            self._push_undo()
            if m.get("steps"):
                m["steps"].extend(steps)
            else:
                m["steps"] = steps
            self._schedule_save()
            self._render_steps(m["steps"])
            self._update_telemetry(m["steps"])
            self.log(f"Recorded {len(steps)} steps. Edit delays, then Save Steps.")

    # ============================================================
    # SETTINGS BINDINGS
    # ============================================================
    def _load_settings(self):
        s = self.cfg.get("settings", {})
        m = float(s.get("delay_multiplier", 1.0))
        self.mult_slider.set(m)
        self.mult_lbl.configure(text=f"Delay multiplier: {m:.2f}x")
        self.chat_var.set(bool(s.get("auto_pause_chat", True)))
        self.guard_var.set(bool(s.get("roblox_only", True)))
        self.cd_var.set(str(safe_int(s.get("post_run_cooldown_ms"), 120)))
        self.hold_var.set(str(safe_int(s.get("min_tap_hold_ms"), 1)))
        self.debounce_var.set(str(safe_int(s.get("trigger_debounce_ms"), 60)))
        self.stuck_var.set(str(safe_int(s.get("stuck_key_timeout_s"), 20)))
        self.burst_var.set(bool(s.get("instant_burst", True)))
        self.transitions_var.set(bool(s.get("smooth_transitions", True)))
        self.topmost_var.set(bool(s.get("always_on_top", False)))
        try:
            self.attributes("-topmost", bool(s.get("always_on_top", False)))
        except Exception:
            pass
        self.ocr_var.set(bool(s.get("bounty_ocr_enabled", False)))
        c = float(s.get("bounty_confidence", 0.6))
        self.conf_slider.set(c)
        self.conf_lbl.configure(text=f"Confidence threshold: {c:.2f}")
        self.bmode.set(s.get("bounty_mode", "Manual"))
        self.binterval.set(str(safe_int(s.get("bounty_poll_ms"), 3000)))
        self._refresh_bounty_labels()

    def on_mult(self, v):
        m = clamp(float(v), 0.5, 2.0)
        self.cfg.setdefault("settings", {})["delay_multiplier"] = round(m, 2)
        self.mult_lbl.configure(text=f"Delay multiplier: {m:.2f}x")
        self._schedule_save()

    def apply_timing(self):
        s = self.cfg.setdefault("settings", {})
        s["post_run_cooldown_ms"] = clamp(safe_int(self.cd_var.get(), 120), 0, 5000)
        s["min_tap_hold_ms"] = clamp(safe_int(self.hold_var.get(), 1), 0, 200)
        s["trigger_debounce_ms"] = clamp(safe_int(self.debounce_var.get(), 60), 0, 1000)
        s["stuck_key_timeout_s"] = clamp(safe_int(self.stuck_var.get(), 20), 3, 600)
        s["instant_burst"] = bool(self.burst_var.get())
        self._schedule_save()
        self.log("Timing settings applied.")

    def on_burst(self):
        self.cfg.setdefault("settings", {})["instant_burst"] = bool(self.burst_var.get())
        self._schedule_save()
        self.log(f"Simultaneous burst {'ON' if self.burst_var.get() else 'OFF'}")

    def on_chat(self):
        self.cfg.setdefault("settings", {})["auto_pause_chat"] = bool(self.chat_var.get())
        self._schedule_save()

    def on_guard(self):
        self.cfg.setdefault("settings", {})["roblox_only"] = bool(self.guard_var.get())
        self._schedule_save()
        self._update_status_pills()
        self.log(f"Roblox guard {'ON' if self.guard_var.get() else 'OFF'}")

    def reset_settings(self):
        if not messagebox.askokcancel(
                "Reset settings",
                "Reset all settings to defaults? Your macros and presets are kept.",
                parent=self):
            return
        self.cfg["settings"] = default_cfg()["settings"]
        self.cfg_mgr._ensure()
        self._schedule_save()
        self._load_settings()
        self._refresh_bounty_labels()
        self._update_status_pills()
        self._toast("Settings reset")

    def on_topmost(self):
        value = bool(self.topmost_var.get())
        self.cfg.setdefault("settings", {})["always_on_top"] = value
        try:
            self.attributes("-topmost", value)
        except Exception:
            pass
        self._schedule_save()

    def on_transitions(self):
        on = bool(self.transitions_var.get())
        self.cfg.setdefault("settings", {})["smooth_transitions"] = on
        if not on:
            if self._transition_job:
                try:
                    self.after_cancel(self._transition_job)
                except Exception:
                    pass
                self._transition_job = None
            try:
                self.title_accent.configure(width=220)
            except Exception:
                pass
        self._schedule_save()

    def reload_hooks(self):
        self._reload_now()
        self.log("Hooks reloaded.")

    def debug_info(self):
        import platform
        return "\n".join([
            f"{APP_NAME} v{APP_VERSION}",
            f"Python: {platform.python_version()} ({platform.architecture()[0]})",
            f"OS: {platform.platform()}",
            f"Frozen exe: {getattr(sys, 'frozen', False)}",
            f"Administrator: {is_admin()}",
            f"Config: {config_path()}",
            f"OCR backend: {self.ocr.backend or 'not initialised'}",
            f"Roblox foreground: {is_roblox_foreground()}",
            f"Profiles: {len(self.cfg.get('profiles', {}))}",
            f"Macros: {sum(len(p.get('macros', [])) for p in self.cfg.get('profiles', {}).values())}",
        ])

    def copy_debug_info(self):
        try:
            self.clipboard_clear()
            self.clipboard_append(self.debug_info())
            self.log("Debug info copied to clipboard.")
        except Exception as e:
            self.log(f"Copy failed: {e}")

    def open_config_folder(self):
        try:
            if sys.platform == "win32":
                os.startfile(config_dir())
            else:
                self.log(f"Config folder: {config_dir()}")
        except Exception as e:
            self.log(f"Could not open config folder: {e}")

    def backup_config(self):
        try:
            import shutil
            dst = os.path.join(app_dir(), f"macros.backup-{datetime.now():%Y%m%d-%H%M%S}.json")
            shutil.copy2(config_path(), dst)
            self.log(f"Config backed up: {dst}")
        except Exception as e:
            self.log(f"Backup failed: {e}")

    def restore_config(self):
        p = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not p:
            return
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.cfg = self.cfg_mgr._merge(default_cfg(), data)
            self.cfg_mgr.data = self.cfg
            self.cfg_mgr._ensure()
            self.cfg_mgr.save()
            self._refresh_profiles()
            self._refresh_macros()
            self._load_settings()
            self._schedule_hooks()
            self.log("Config restored.")
        except Exception as e:
            self.log(f"Restore failed: {e}")

    # ============================================================
    # BOUNTY
    # ============================================================
    def _refresh_bounty_labels(self):
        s = self.cfg.get("settings", {})
        r = s.get("bounty_region")
        region = f"Region: {r[0]},{r[1]} -> {r[2]},{r[3]}" if r else "Region: not set"
        self.region_lbl.configure(text=region)
        self.side_region.configure(text=region)
        self.total_lbl.configure(text=f"Session Bounty Total: {self.bounty_total:+d}")
        self.side_bounty_total.configure(text=f"{self.bounty_total:+d}")
        self.last_lbl.configure(text=f"Last: {self.last_text or '-'} | Confidence: {self.last_conf:.2f}")
        self.side_bounty_last.configure(text=f"Last: {self.last_text or '-'}")
        self.side_bounty_conf.configure(text=f"Confidence: {self.last_conf:.2f}")
        kd = self.bounty_gains / max(1, self.bounty_losses)
        self.kd_lbl.configure(text=f"Gains: {self.bounty_gains}  Losses: {self.bounty_losses}  K/D: {kd:.2f}")
        self._draw_bounty_spark()
        if not s.get("bounty_ocr_enabled", False):
            self.ocr_status.configure(text="Status: disabled (no overhead)", text_color=MUTED)
            return
        # Never initialise the OCR engine on the UI thread: RapidOCR loads
        # ONNX models and would freeze the window for seconds.
        backend = self.ocr.backend
        self.ocr_status.configure(
            text=(f"Status: ready ({backend}) | Mode: {s.get('bounty_mode', 'Manual')}" if backend
                  else f"Status: enabled - engine starts on first scan | Mode: {s.get('bounty_mode', 'Manual')}"),
            text_color=(SUCCESS if backend else MUTED))

    def on_ocr(self):
        self.cfg.setdefault("settings", {})["bounty_ocr_enabled"] = bool(self.ocr_var.get())
        self._schedule_save()
        self._refresh_bounty_labels()
        self._apply_bounty_poll()

    def on_conf(self, v):
        self.cfg.setdefault("settings", {})["bounty_confidence"] = round(clamp(float(v), 0, 1), 2)
        self.conf_lbl.configure(text=f"Confidence threshold: {float(v):.2f}")
        self._schedule_save()

    def on_bounty_mode(self):
        self.cfg.setdefault("settings", {})["bounty_mode"] = self.bmode.get()
        self._schedule_save()
        self._refresh_bounty_labels()
        self._apply_bounty_poll()

    def apply_bounty(self):
        s = self.cfg.setdefault("settings", {})
        s["bounty_poll_ms"] = clamp(safe_int(self.binterval.get(), 3000), 1000, 60000)
        s["bounty_mode"] = self.bmode.get()
        self.binterval.set(str(s["bounty_poll_ms"]))
        self._schedule_save()
        self._refresh_bounty_labels()
        self._apply_bounty_poll()
        self.log("Bounty settings saved.")

    def reset_bounty(self):
        self.bounty_total = 0
        self.last_conf = 0.0
        self.last_text = ""
        self.bounty_history = []
        self.bounty_gains = 0
        self.bounty_losses = 0
        self._refresh_bounty_labels()
        self.log("Bounty total reset.")

    def select_region(self):
        try:
            ov = ctk.CTkToplevel(self)
            ov.attributes("-fullscreen", True)
            ov.attributes("-alpha", 0.22)
            ov.configure(fg_color="#000000")
            ov.attributes("-topmost", True)
        except Exception as e:
            self.log(f"Region selector failed: {e}")
            return
        start = {"x": 0, "y": 0}
        rect = {"id": None}
        cv = tk.Canvas(ov, bg="#111111", highlightthickness=0, cursor="cross")
        cv.pack(fill="both", expand=True)
        cv.create_text(20, 20, anchor="nw", fill="#FF4B5C",
                       text="Drag a box over the bounty text. Release to save. Esc cancels.",
                       font=("Segoe UI", 15, "bold"))

        def down(e):
            start["x"], start["y"] = e.x_root, e.y_root
            if rect["id"]:
                cv.delete(rect["id"])
            rect["id"] = cv.create_rectangle(e.x, e.y, e.x, e.y, outline=ACCENT, width=2)

        def drag(e):
            if not rect["id"]:
                return
            cv.coords(rect["id"], start["x"] - ov.winfo_rootx(), start["y"] - ov.winfo_rooty(), e.x, e.y)

        def up(e):
            x1, y1, x2, y2 = start["x"], start["y"], e.x_root, e.y_root
            try:
                ov.destroy()
            except Exception:
                pass
            if abs(x2 - x1) < 10 or abs(y2 - y1) < 10:
                return
            self.cfg.setdefault("settings", {})["bounty_region"] = [
                min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)]
            self._schedule_save()
            self._refresh_bounty_labels()
            self.log(f"Region saved: {self.cfg['settings']['bounty_region']}")

        def cancel(_=None):
            try:
                ov.destroy()
            except Exception:
                pass
        cv.bind("<ButtonPress-1>", down)
        cv.bind("<B1-Motion>", drag)
        cv.bind("<ButtonRelease-1>", up)
        ov.bind("<Escape>", cancel)
        ov.focus_force()

    def scan_now(self, reason="manual"):
        s = self.cfg.get("settings", {})
        if not s.get("bounty_ocr_enabled", False):
            if reason == "manual":
                self.log("Enable Bounty OCR first (Settings tab).")
            return
        region = s.get("bounty_region")
        if not region:
            if reason == "manual":
                self.log("Select a screen region first (Bounty tab).")
            return
        if self.scan_busy:
            return
        self.scan_busy = True

        def work():
            try:
                ok, backend, err = self.ocr.ensure()
                if not ok:
                    self.after(0, lambda: self.ocr_status.configure(
                        text=f"Status: unavailable - {err}", text_color=WARN))
                    if reason == "manual":
                        self.after(0, lambda: self.log(f"OCR unavailable: {err}"))
                    return
                img = self.ocr.capture(region)
                text, conf = self.ocr.read(img)
                delta, clean = parse_bounty_delta(text)
                self.after(0, lambda: self._bounty_result(delta, conf, clean, reason))
            except Exception as e:
                self.after(0, lambda: self.log(f"OCR error: {e}"))
            finally:
                self.scan_busy = False
        threading.Thread(target=work, daemon=True).start()

    def _bounty_result(self, delta, conf, text, reason):
        self.last_conf = float(conf or 0)
        self.last_text = str(text or "")[:80]
        thr = float(self.cfg.get("settings", {}).get("bounty_confidence", 0.6))
        if conf < thr:
            self.log(f"OCR low confidence {conf:.2f} < {thr:.2f} - skipped")
        elif delta is None:
            self.log(f"OCR no +X/-X found (conf {conf:.2f})")
        else:
            self.bounty_total += int(delta)
            if delta > 0:
                self.bounty_gains += 1
            elif delta < 0:
                self.bounty_losses += 1
            self.bounty_history.append(self.bounty_total)
            if len(self.bounty_history) > 80:
                self.bounty_history.pop(0)
            self.log(f"Bounty {delta:+d} ({reason}, conf {conf:.2f}) -> total {self.bounty_total:+d}")
        self._refresh_bounty_labels()

    def _apply_bounty_poll(self):
        if self.poll_job:
            self.after_cancel(self.poll_job)
            self.poll_job = None
        s = self.cfg.get("settings", {})
        if s.get("bounty_ocr_enabled", False) and s.get("bounty_mode") == "Interval":
            self._poll_tick()

    def _poll_tick(self):
        if self.poll_job:
            self.after_cancel(self.poll_job)
            self.poll_job = None
        s = self.cfg.get("settings", {})
        if not s.get("bounty_ocr_enabled", False) or s.get("bounty_mode") != "Interval":
            return
        if (not s.get("roblox_only", True)) or is_roblox_foreground():
            self.scan_now("interval")
        self.poll_job = self.after(
            clamp(safe_int(s.get("bounty_poll_ms"), 3000), 1000, 60000), self._poll_tick)

    def _on_complete(self, macro):
        def do():
            s = self.cfg.get("settings", {})
            if s.get("bounty_ocr_enabled", False) and s.get("bounty_mode") == "Post-combo":
                self.after(350, lambda: self.scan_now("post-combo"))
        try:
            self.after(0, do)
        except Exception:
            pass


HELP_TEXT = """GORIANNE'S PvP MACRO - HELP

QUICK START
1. Combos tab: press Add to create a macro.
2. Click "Press Key..." and press the key or mouse button that should start it.
3. Add, record or import steps (Z/X/C/V skills, M1, sword, gun...).
4. Press Enable in the header (or Home) to arm your triggers.
5. F10 pauses/resumes, F12 is the kill switch.

TRIGGER MODES
Run Once        - one run per tap.
Hold to Repeat  - loops while the trigger is held.
Toggle Loop     - tap once to start, tap again to stop.

WEAPON SLOTS
When a preset changes weapon the loader presses:
1 = Melee, 2 = Fruit, 3 = Sword, 4 = Gun
with an 80 ms settle delay.

BLOX FRUITS PVP TIPS
- A combo is usually opener -> stun/grab -> Z/X/C/V skills -> M1 -> finisher.
- Keep 25-40 ms between different skills; the same key may burst.
- Aim before the combo. Presets marked CAM need manual mouse movement.
- Split long combos into opener / extender / finisher macros.
- Match the combo to your build (sword main vs fruit main).
- After a full combo, wait about 18 s for C-move cooldowns.

PRESETS
Search anything: godhuman, dark blade, sa, cdk, sanc, trex...
- SA = Sanguine Art, SAnc = Shark Anchor, GH = Godhuman, DB = Dark Blade.
- Favorites and Recent filters sit above the results.
- "Save as Preset" in the Combos banner stores your own combo.
- User presets can be exported and imported from Settings.

SAFETY
- Roblox-only guard blocks input outside the game (on by default).
- Chat auto-pauses on / Enter Esc.
- Held keys are released on stop, kill, focus loss or watchdog timeout.
- Only one copy of the app can run at a time.

SHORTCUTS
Ctrl+S  save steps          Ctrl+N  new macro
Ctrl+D  duplicate macro     Ctrl+R  test fire
Ctrl+F  preset search       Ctrl+Z / Ctrl+Y  undo / redo
Delete  remove selected steps (not while typing in a box)

VERSION HISTORY
v3.1.0 - 2026-12-18
  Dashboard UI, 89 searchable presets, weapon-slot loading, bounty OCR,
  favorites/recents, user presets, bounty sparkline, toasts, automatic
  stuck-key watchdog, single-instance, crash log, config fallback and
  atomic saves, screen-size clamping, dark title bar.
v3.0.0 - 2026-12-18
  Gorianne rebrand of the TGMacro-derived engine: Roblox guard, chat pause,
  F10/F12, key-repeat rejection, per-macro cooldown, held-key release,
  portable macros.json.

THIRD-PARTY NOTICES
Bundled open-source components and licenses are listed in
THIRD_PARTY_LICENSES.txt next to the app.
"""

CHEAT_SHEET_TEXT = """TIMING & INSTINCT CHEAT-SHEET

STARTING DELAYS (ms, at about 50 ms ping)
These are starting estimates built from cooldowns, lockout windows and a few known waits. Expect to tune them by roughly +/-30%.

GH-Z 850 | GH-X tap 350 | GH-X hold h650 then 500 | GH-C tap 400 | GH-C hold h500 then 900
SA-Z 800 | SA-C 450 (stays inside the 1.2 s lock) | SA-X 450
DB-Z 220 | DB-X 250
CDK-Z hold h1000 then 120 | CDK-X 450
EC-C 550 | EC-Z tap 450 | EC-Z hold h700 then 150 | EC-X 500
Tushita-Z hold h700 then 120 | Tushita-X 500
Yama-X / Yama-Z 450
Shark Anchor Z hold h500 then 300 | Shark Anchor X 550
Gravity Blade Z 250 | Gravity Blade X 400
Spikey Trident X 350 | Spikey Trident Z 400
Skull Guitar X / Z 300 | Kabucha X 220
Portal X 400 | Portal Z 1000

GH Z gets the longest wait because it's a dash plus a flurry of punches. Pressing too early cuts the punches, and too late lets the target escape.

TIMING FACTS
- Sanguine Art C pulls the target in and stops them dashing, using Flash Step, or using moves for about 1.2 seconds. After SA C, chain the next move quickly while they are locked.
- Cyborg V3 only lasts about 6.5 seconds, so any combo that uses it has to finish inside that window.
- One wiki entry says the Stun -> Dark Blade Z -> Godhuman X -> C -> Dark Blade X combo can be done in about 2 seconds if you're fast. That gives roughly 400 ms per move.
- After jumping out of Portal V, one combo waits about 0.5 s and another about 0.75 s before the next move.
- One long Portal combo waits 2.5 seconds after exiting Portal before it uses Sanguine Art C.
- Lightning combos can extend by casting Lightning Z at the cloud, then continuing after a 2-4 second delay.
- Godhuman costs 25, 35 and 75 energy for Z, X and C, with 8, 11 and 17 second cooldowns. Sanguine Art costs 20, 30 and 75 energy, with 8, 11 and 18 second cooldowns. A macro can't see your energy bar, so a full GH + SA chain won't work on low energy.

INSTINCT RULES (UPDATE 30 META)
- A macro can't react to Instinct, so the opener has to reliably break it.
- Always break Instinct: Electric Claw C, Gravity Blade Z, and a held Cursed Dual Katana Z.
- Break Instinct on a direct hit or first slash: Godhuman X, Sanguine Art Z, Shark Anchor X.
- Never break Instinct: Spikey Trident X and Dragonheart Z - use them mid-combo, never as an opener.

OUTDATED INFORMATION & MASTERY
- Update 26.8 removed the Instinct break from Portal Z's final hit and from Dragonheart Z.
- Update 24 gave enemies about 60 invincibility frames when forced out of Portal V, which killed the infinite Portal loops. This is why preset #15 is flagged likely broken.
- Update 29.6 cut Devourer of Worlds' (Sanguine Art C) range by 15% and its hitbox by 10%.
- You need 350 mastery for Godhuman C, Sanguine Art C and Shark Anchor X, and 375 for CDK X, or the combo stalls.
- Excluded entry (source #36): Portal + Dragonheart (nerfed). Dragonheart Z is now a carry move, not an opener, and Dragonheart X still breaks Instinct on the initial hit so it works as a closer. The old Portal + Dragonheart meta combos on the wiki predate the nerfs, so they were left out. It is not a preset.

MAKING IT WORK AS A MACRO
- Split long combos into 2-3 hotkeys rather than one long macro. The macro can't see whether the opponent Instinct-tricked. Opener, extender and finisher on separate keys let you stop and re-aim if the first hit whiffs.
- Ping compensation: under about 60 ms, use the numbers as written. At 60-120 ms, add roughly 60 ms after grab or pull moves (GH-Z, SA-Z, SA-C, Portal-Z). Above that, stick to the easy and very easy combos.
- Tuning order: test one combo at a time with a friend or alt in a private server. Change one delay at a time in 25 ms steps. Start with the GH-Z or SA-Z wait, because that's where most failures happen.
- Pick sword-main combos for sword builds. A sword-main combo on a fruit build does a fraction of the damage, so match the combo's tag to your stats.
- Cooldowns limit loops. After a full round, wait about 18 s before repeating a chain that includes C moves. The longest cooldowns are GH-C at 17 s and SA-C at 18 s, and Electric Claw C and Shark Anchor X are 17 s and 13.5 s. Fill the gap with M1 spam or Flash Step.
- Re-test after the next update. The latest numbered update in the source is 30.1 and a Christmas update window has been mentioned, so timings and Instinct breaks may shift.
- Timing disclaimer: the published sources list move order but rarely millisecond delays. The numbers are starting estimates built from cooldowns, lockout windows and a few specific waits; expect to tune them by roughly +/-30%.
- Stun definition: Stun is any reliable stun: Dark-C (h350) then 100, Rumble-X then 300, Ice-C then 350, or Lightning-X then 300.
- Notation reminder: [M] [F] [S] [G] means press the melee, fruit, sword or gun slot, then wait 80 ms. A number after a move is the wait before the next input, in milliseconds. (t) is a tap and (hNNN) is a hold for NNN ms. CAM means the combo needs a camera or aim change that a macro can't do on its own, so mouse movement or manual input is needed.

Source credit: Move orders and ratings compiled from Blox Fruits Fandom wiki combo pages, bloxfruitswiki.org, gobloxy, Gamersberg's Sanguine Art page, and Timesaver's Update 30 combo guide (checked December 7, 2026). Delays are starting estimates.
"""


# ============================================================
# PROCESS / DISTRIBUTION HELPERS
# ============================================================
_MUTEX_HANDLE = None


def acquire_single_instance(name="GoriannePvPMacro-SingleInstance"):
    """One instance only: two copies would install duplicate global hooks."""
    global _MUTEX_HANDLE
    if sys.platform != "win32":
        return True
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
        handle = kernel32.CreateMutexW(None, False, str(name))
        already_running = ctypes.get_last_error() == 183  # ERROR_ALREADY_EXISTS
        if already_running:
            return False
        _MUTEX_HANDLE = handle
        return True
    except Exception:
        return True


def enable_dark_titlebar(window):
    if sys.platform != "win32":
        return
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id()) or window.winfo_id()
        value = ctypes.c_int(1)
        for attr in (20, 19):  # DWMWA_USE_IMMERSIVE_DARK_MODE (new/old builds)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, attr, ctypes.byref(value), ctypes.sizeof(value)) == 0:
                break
    except Exception:
        pass


def install_crash_handlers(app):
    """With --noconsole, unhandled errors are otherwise invisible."""
    import traceback

    def handle(exc_type, exc, tb):
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        try:
            path = os.path.join(config_dir(), "crash.log")
            with open(path, "a", encoding="utf-8") as f:
                f.write(f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}]\n{text}")
        except Exception:
            path = None
        try:
            messagebox.showerror(
                "Unexpected error",
                f"Something went wrong:\n\n{exc}\n\n"
                + (f"Details were written to:\n{path}" if path else "Could not write a crash log."))
        except Exception:
            pass

    sys.excepthook = handle
    try:
        app.report_callback_exception = handle
    except Exception:
        pass


if __name__ == "__main__":
    os.makedirs(app_dir(), exist_ok=True)
    set_app_user_model_id()
    if not acquire_single_instance():
        _root = tk.Tk()
        _root.withdraw()
        messagebox.showinfo(APP_NAME, "Gorianne's PvP Macro is already running.")
        _root.destroy()
        sys.exit(0)
    app = MacroHubApp()
    install_crash_handlers(app)
    app.mainloop()





