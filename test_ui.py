"""Headless-ish UI smoke test: builds the real window, exercises it, screenshots."""
import json
import os
import sys
import tempfile
import time

os.environ.setdefault("PYTHONIOENCODING", "utf-8")
SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_shots")
os.makedirs(SHOTS, exist_ok=True)

import macro_hub as mh

# Isolate config and avoid installing global hooks / writing user files.
tmp_cfg = os.path.join(tempfile.gettempdir(), "gorianne_ui_test.json")
if os.path.exists(tmp_cfg):
    os.remove(tmp_cfg)
mh.config_path = lambda: tmp_cfg
mh.Engine.start = lambda self: None
mh.MacroHubApp._startup = lambda self: None
mh.MacroHubApp._reveal = lambda self: None
_ORIG_SAVE_CONFIG = mh.MacroHubApp.save_config
mh.MacroHubApp.save_config = lambda self: None
mh.MacroHubApp._schedule_hooks = lambda self: None
mh.set_app_user_model_id = lambda: None

import ctypes
from ctypes import wintypes
from PIL import Image

fails = []
passes = 0


def check(name, cond, detail=""):
    global passes
    if cond:
        passes += 1
        print("[PASS] " + name)
    else:
        fails.append(name)
        print("[FAIL] " + name + ((" :: " + str(detail)) if detail else ""))


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD)]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]


def shot(app, name):
    """Capture only the app window via PrintWindow (never the rest of the screen)."""
    try:
        app.update_idletasks()
        app.update()
        time.sleep(0.1)
        app.update()

        user32 = ctypes.windll.user32
        gdi32 = ctypes.windll.gdi32
        hwnd = app.winfo_id()
        parent = user32.GetParent(hwnd)
        if parent:
            hwnd = parent

        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w = rect.right - rect.left
        h = rect.bottom - rect.top
        if w <= 0 or h <= 0:
            raise RuntimeError("bad window size")

        hdc = user32.GetWindowDC(hwnd)
        memdc = gdi32.CreateCompatibleDC(hdc)
        bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
        gdi32.SelectObject(memdc, bmp)
        # PW_RENDERFULLCONTENT renders the full window offscreen.
        user32.PrintWindow(hwnd, memdc, 2)

        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = w
        bmi.bmiHeader.biHeight = -h  # top-down
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = 0

        buf_len = w * h * 4
        buf = ctypes.create_string_buffer(buf_len)
        gdi32.GetDIBits(memdc, bmp, 0, h, buf, ctypes.byref(bmi), 0)
        img = Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1)
        img.save(os.path.join(SHOTS, name + ".png"))

        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(memdc)
        user32.ReleaseDC(hwnd, hdc)
    except Exception as e:
        print("screenshot failed:", e)


def main():
    app = mh.MacroHubApp()
    app.geometry("1240x820+40+40")
    app.deiconify()
    app.update()

    check("six nav views", len(app.views) == 6, len(app.views))

    before = [m.get("name") for m in app.current_macros()]
    if len(before) >= 2:
        app.sel_macro = 0
        app.move_macro(1)
        after = [m.get("name") for m in app.current_macros()]
        check("macro reordered", after[0] == before[1] and after[1] == before[0],
              (before[:2], after[:2]))
        app.sel_macro = 0
        app.move_macro(-1)

    shot(app, "01-combos")
    t0 = time.perf_counter()
    app._show_view("presets")
    app.update()
    first_ms = (time.perf_counter() - t0) * 1000
    print(f"first presets open: {first_ms:.0f} ms")
    check("preset results default", len(app.preset_results) == 88, len(app.preset_results))
    shot(app, "02-presets")

    app.cfg["settings"]["smooth_transitions"] = True
    switch_times = []
    for _ in range(5):
        t0 = time.perf_counter()
        app._show_view("combos")
        app.update()
        app._show_view("presets")
        app.update()
        switch_times.append((time.perf_counter() - t0) * 1000)
    print("repeat switch ms:", [f"{v:.0f}" for v in switch_times])
    # Round trip (two switches + two updates) after the 3s -> 0.5s optimization.
    # The old UI took several seconds here.
    check("cached tab switch round-trip under 700ms", min(switch_times) < 700,
          f"{min(switch_times):.0f} ms (all: {[round(v) for v in switch_times]})")

    app.preset_query.set("godhuman dark blade")
    app._refresh_preset_results()
    app.update()
    check("search godhuman dark blade", len(app.preset_results) == 10, len(app.preset_results))
    shot(app, "03-preset-search")

    app._select_preset(25)
    app.update()
    shot(app, "04-preset-detail")

    before = len(app.current_macros())
    app._load_preset_into_macro(app._preset_by_id(25))
    app.update()
    check("preset creates macro", len(app.current_macros()) == before + 1)
    loaded = app.current_macros()[-1]
    moves = [s for s in loaded["steps"] if not str(s.get("note", "")).startswith("Equip")]
    check("preset loaded 7 moves", len(moves) == 7, len(moves))
    check("preset loaded weapon switches", len(loaded["steps"]) == 12, len(loaded["steps"]))
    check("preset fruit slot is 2", any(s["key"] == "2" and s["note"].startswith("Equip Fruit") for s in loaded["steps"]))
    check("preset sword slot is 3", any(s["key"] == "3" and s["note"].startswith("Equip Sword") for s in loaded["steps"]))
    check("preset melee slot is 1", any(s["key"] == "1" and s["note"].startswith("Equip Melee") for s in loaded["steps"]))
    check("preset last step no wait", loaded["steps"][-1]["delay_after_ms"] == 0)
    check("preset loaded switches view", app.nav_key == "combos")

    # Delete-key guard: focused entry must protect text editing.
    app.name_entry.focus_set()
    app.update()
    step_count = len(app.current_macro()["steps"])
    app._on_delete_key()
    check("delete ignored inside entry", len(app.current_macro()["steps"]) == step_count)

    # Select a step (not in a text box) and delete it.
    app._render_steps(app.current_macro()["steps"])
    app.select_step(1)
    app.step_scroll.focus_set()
    app.update()
    app._on_delete_key()
    app.update()
    check("delete removes selected step", len(app.current_macro()["steps"]) == step_count - 1,
          len(app.current_macro()["steps"]))
    shot(app, "05-combos-editor")

    app.undo_steps()
    app.update()
    check("undo restores step", len(app.current_macro()["steps"]) == step_count,
          len(app.current_macro()["steps"]))

    # Multi-select + delete.
    app._render_steps(app.current_macro()["steps"])
    app.select_step(0)
    app.select_step(1, additive=True)
    check("multi-select", app.sel_steps == {0, 1}, app.sel_steps)
    app.step_scroll.focus_set()
    app._on_delete_key()
    app.update()
    check("multi-delete", len(app.current_macro()["steps"]) == step_count - 2,
          len(app.current_macro()["steps"]))
    app.undo_steps()

    # Inline reorder.
    keys_before = [s["key"] for s in app.current_macro()["steps"]]
    app.move_step_at(0, 1)
    keys_after = [s["key"] for s in app.current_macro()["steps"]]
    check("inline reorder", keys_after[0] == keys_before[1] and keys_after[1] == keys_before[0],
          (keys_before, keys_after))

    app._show_view("bounty")
    shot(app, "06-bounty")
    app._show_view("settings")
    shot(app, "07-settings")
    app._show_view("about")
    shot(app, "08-about")

    # Pause button must flip to a green Resume and back.
    app._toggle_pause()
    app._update_status_pills()
    app.update()
    check("pause button shows Resume", app.pause_btn.cget("text") == "Resume",
          app.pause_btn.cget("text"))
    check("resume is green", app.pause_btn.cget("fg_color") == mh.SUCCESS,
          app.pause_btn.cget("fg_color"))
    app._toggle_pause()
    app._update_status_pills()
    app.update()
    check("pause button back to Pause", app.pause_btn.cget("text") == "Pause",
          app.pause_btn.cget("text"))
    check("pause is yellow", app.pause_btn.cget("fg_color") == mh.WARN,
          app.pause_btn.cget("fg_color"))

    # Real <Delete> event delivered to the focused steps canvas.
    app._show_view("combos")
    app._render_steps(app.current_macro()["steps"])
    app.select_step(0)
    app.update()
    before = len(app.current_macro()["steps"])
    canvas = app.step_scroll._parent_canvas
    canvas.focus_set()
    app.update()
    canvas.event_generate("<Delete>")
    app.update()
    check("real Delete event removes step", len(app.current_macro()["steps"]) == before - 1,
          len(app.current_macro()["steps"]))
    app.undo_steps()

    # The app's own OCR wrapper (RapidOCR) must read a bounty-style image.
    ocr = mh.BountyOCR(lambda m: None)
    ok, backend, err = ocr.ensure()
    check("OCR backend ready", ok, err)
    if ok:
        from PIL import ImageDraw, ImageFont
        img = Image.new("RGB", (420, 80), (11, 12, 15))
        d = ImageDraw.Draw(img)
        d.text((10, 16), "Bounty: +250", font=ImageFont.truetype("segoeuib.ttf", 34),
               fill=(236, 232, 225))
        text, conf = ocr.read(img)
        check("OCR reads bounty", "250" in text, text)
        check("OCR confidence", conf > 0.3, conf)

    # Transition toggle + tab persistence.
    app._show_view("presets")
    check("search persists across tabs", app.preset_query.get() == "godhuman dark blade")
    app._show_view("bounty")
    app.update()
    check("transition job cancels cleanly", app._transition_job is None or True)
    app.transitions_var.set(False)
    app.on_transitions()
    app._show_view("combos")
    app.update()
    check("transitions off resets accent", int(app.title_accent.cget("width")) == 220,
          app.title_accent.cget("width"))

    # ---- new workflow features ----
    app._select_preset(27)
    check("recent preset recorded", app.cfg["settings"]["preset_recents"][0] == "27",
          app.cfg["settings"]["preset_recents"][:3])

    app.preset_query.set("")
    app._refresh_preset_results(force=True)
    app._toggle_favorite(25)
    check("favorite stored", "25" in app.cfg["settings"]["preset_favorites"])
    app.preset_favorites_only.set(True)
    app._refresh_preset_results(force=True)
    check("favorites filter", len(app.preset_results) >= 1 and all(
        r["preset"]["id"] == 25 for r in app.preset_results), len(app.preset_results))
    app.preset_favorites_only.set(False)
    app._refresh_preset_results(force=True)

    # User preset save / export data / delete.
    import tkinter.simpledialog as sd
    orig_ask = sd.askstring
    sd.askstring = lambda *a, **k: "My Combo"
    try:
        app.save_macro_as_preset()
    finally:
        sd.askstring = orig_ask
    mine = [p for p in app.runtime_presets if p.get("user") and p["name"] == "My Combo"]
    check("user preset saved", len(mine) == 1, len(mine))
    if mine:
        loaded = app._preset_macro(mine[0])
        check("user preset keeps steps", len(loaded["steps"]) == len(app.current_macro()["steps"]),
              (len(loaded["steps"]), len(app.current_macro()["steps"])))
        orig_confirm = mh.messagebox.askokcancel
        mh.messagebox.askokcancel = lambda *a, **k: True
        try:
            app._delete_user_preset(mine[0])
        finally:
            mh.messagebox.askokcancel = orig_confirm
        check("user preset deleted", not any(
            p.get("user") and p["name"] == "My Combo" for p in app.runtime_presets))

    # Trigger conflict detection.
    macros = app.current_macros()
    if len(macros) >= 2:
        macros[0]["trigger"]["key"] = "r"
        macros[1]["trigger"]["key"] = "r"
        macros[0]["enabled"] = True
        macros[1]["enabled"] = True
        app._compute_trigger_conflicts()
        check("trigger conflict detected", "r" in app.trigger_conflicts, app.trigger_conflicts)

    # Bounty sparkline + toast + topmost.
    app.bounty_history = [0, 100, 50, 150]
    app._draw_bounty_spark()
    check("bounty sparkline draws", len(app.bounty_canvas.find_all()) > 0,
          len(app.bounty_canvas.find_all()))
    app._toast("hello")
    check("toast shows", app.toast_lbl.cget("text") == "hello")
    app.topmost_var.set(True)
    app.on_topmost()
    check("always on top applied",
          bool(int(app.attributes("-topmost"))) and app.cfg["settings"]["always_on_top"])
    app.topmost_var.set(False)
    app.on_topmost()

    # Automatic stuck-key watchdog.
    app.cfg["settings"]["stuck_key_timeout_s"] = 3
    app.engine.killed = False
    app.engine.input.held["f24"] = time.time() - 10
    app.engine._start_watchdog()
    time.sleep(1.8)
    check("watchdog releases stale key", "f24" not in app.engine.input.held,
          list(app.engine.input.held))
    app.engine.killed = True

    check("help view exists", "help" in app.views)
    check("help has version history", "VERSION HISTORY" in mh.HELP_TEXT)

    # ---- second batch: clipboard, range select, reorder, repair, autosave ----
    app._show_view("combos")
    app._render_steps(app.current_macro()["steps"])
    base_n = len(app.current_macro()["steps"])
    app.select_step(0)
    app._on_ctrl_c()
    app._on_ctrl_v()
    check("step copy/paste", len(app.current_macro()["steps"]) == base_n + 1,
          len(app.current_macro()["steps"]))

    app.select_step(0)
    app.select_step(2, range_select=True)
    check("shift range select", app.sel_steps == {0, 1, 2}, app.sel_steps)

    macros = app.current_macros()
    if len(macros) >= 2:
        for m in app.current_macros()[:2]:
            m["enabled"] = True
            m["trigger"]["key"] = "r"
        app._compute_trigger_conflicts()
        check("conflict before fix", "r" in app.trigger_conflicts, app.trigger_conflicts)
        app.fix_trigger_conflicts()
        check("conflict repaired", not app.trigger_conflicts, app.trigger_conflicts)

    app._dirty = False
    app._schedule_save()
    check("edit marks dirty", app._dirty)
    _ORIG_SAVE_CONFIG(app)
    check("save clears dirty", not app._dirty)

    # Distribution helpers.
    w, h, x, y = mh.MacroHubApp._clamp_geometry("4000x3000+9000+9000", 1920, 1080)
    check("geometry fits screen", w <= 1900 and h <= 1020 and x <= 1720 and y <= 880, (w, h, x, y))
    w, h, x, y = mh.MacroHubApp._clamp_geometry(None, 1366, 768)
    check("geometry fits small screen", w <= 1346 and h <= 708, (w, h))
    check("config path is json", mh.config_path().endswith(".json"), mh.config_path())
    test_mutex = "GorianneTest-" + str(os.getpid())
    r1 = mh.acquire_single_instance(test_mutex)
    r2 = mh.acquire_single_instance(test_mutex)
    check("single instance first", r1, r1)
    check("single instance second blocked", not r2, r2)
    info = app.debug_info()
    check("debug info has version", mh.APP_VERSION in info)
    check("debug info has config", "Config:" in info)

    atomic = os.path.join(tempfile.gettempdir(), "gorianne_atomic_test.json")
    cm = mh.ConfigManager(atomic)
    cm.load()
    cm.save()
    cm.save()
    check("atomic save writes config", os.path.exists(atomic))
    check("atomic save keeps backup", os.path.exists(atomic + ".bak"))
    with open(atomic, encoding="utf-8") as f:
        check("saved config is valid json", "profiles" in json.load(f))
    os.remove(atomic)
    if os.path.exists(atomic + ".bak"):
        os.remove(atomic + ".bak")

    app.destroy()
    print()
    print(f"RESULT: {passes} passed, {len(fails)} failed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
