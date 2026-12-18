![Gorianne's PvP Macro](docs/banner.png)

# Gorianne's PvP Macro

[![Version](https://img.shields.io/badge/version-3.1.0-A81C24)](https://github.com/anastvzhia/gorianne-pvp-macro/releases)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-111113)]()
[![License](https://img.shields.io/badge/license-MIT-A81C24)](LICENSE)
[![Discord](https://img.shields.io/badge/Discord-join-5865F2)](https://discord.gg/cDQTRkpeJ)
[![YouTube](https://img.shields.io/badge/YouTube-Gorianne-FF0000)](https://www.youtube.com/@Gorianne)

A Blox Fruits PvP macro dashboard built on customtkinter.

- **Combos** - macro editor with trigger capture, recorder, step list, undo/redo,
  templates, slot shifting, timing offset and a dry run.
- **Presets** - 89 bundled PvP combos with a fast searchable library, filters,
  alias-aware highlighting, step details, Stun source selection, "Load into
  Macro", "Copy Sequence" and a Timing & Instinct cheat-sheet. Favorites and
  Recent filters, plus your own presets (save from a macro, export/import).
- **Safety** - automatic stuck-key watchdog, trigger-conflict warnings and
  one-click repair, single-instance protection and crash logging.
- **Editing** - step copy/paste (Ctrl+C/V), Shift-range and Ctrl multi-select,
  macro reordering, periodic autosave, rotating `gorianne.log`, and a settings
  reset.
- **Bounty** - optional OCR bounty tracking (screen region, session total,
  confidence threshold, manual / post-combo / interval modes).
- **Settings** - speed, safety, transitions, OCR options, config backup/restore.
- **About** - version, links and credits.

The macro engine keeps the original behaviours: Roblox-only foreground guard,
chat auto-pause, F10 pause, F12 kill switch, held-key release, per-macro
cooldown, key-repeat rejection, mouse + keyboard triggers, and the existing
`macros.json` format (new fields are additive and old files still load).

## Files

| File | Purpose |
| --- | --- |
| `macro_hub.py` | UI + macro engine |
| `presets_data.py` | the 89 bundled presets |
| `presets_library.py` | search, highlighting, step parsing, duration |
| `icon.ico` | app icon / portrait |
| `macros.json` | portable config (created next to the exe) |

## Run from source

```bat
python macro_hub.py
```

## Build

```bat
python -m PyInstaller --noconsole --onefile --uac-admin --icon=icon.ico --add-data "icon.ico;." --name "Gorianne's PvP Macro" macro_hub.py
```

The exe asks for administrator rights (`--uac-admin`) so synthetic input can
reach an elevated Roblox process.

## Screenshots

| Combos | Presets | Settings |
| --- | --- | --- |
| ![Combos](docs/screens/combos.png) | ![Presets](docs/screens/presets.png) | ![Settings](docs/screens/settings.png) |

## Distribution & reliability

- Config lives next to the exe when that folder is writable, otherwise in
  `%APPDATA%\GoriannePvPMacro` (so it still works from Program Files).
- `macros.json` is written atomically (`.tmp` + `os.replace`) with a `.bak` copy.
- Window size/position is remembered and always clamped to the current screen
  (works on 1366x768 laptops and multi-monitor setups).
- Single instance: launching a second copy is blocked (two copies would install
  duplicate global hooks).
- Unhandled errors are written to `crash.log` and shown in a dialog instead of
  disappearing in a `--noconsole` build.
- Dark Windows title bar, `_MEIPASS`-aware icon loading and an AppUserModelID.
- Settings has **Copy Debug Info** and **Open Config Folder** for support.
- Missing Python packages are auto-installed on source runs, and the exe
  bundles everything including the OCR engine.

## Tests

```bat
python preset_selftest.py
python test_ui.py
```

- `preset_selftest.py` - 68 checks: preset ids/count, every documented search
  count (godhuman 39, godhuman dark blade 10, sa 37, cdk 19, ...), related-tag
  chips, highlighting boundaries, step parsing, Stun mapping, weapon-slot
  switches and duration.
- `test_ui.py` - 59 checks: builds the real window, switches views, searches,
  loads a preset, verifies `Delete` removes steps (including a real
  `<Delete>` event) but is ignored inside text entries, multi-select delete,
  inline reorder, undo, Pause/Resume colours, OCR, tab-state persistence,
  geometry clamping, single-instance mutex, atomic config save and debug info.
  It also writes window-only screenshots to `ui_shots/` (never the rest of the
  desktop).

## Performance notes

Measured on the original machine:

- First Presets open: ~0.86 s (was ~3 s per render).
- Cached tab switch: ~0.28 s (was ~1 s).
- Idle CPU: ~31 ms per 3 s (~1 % of one core), 66 MB working set.

What changed: the preset list is a single native Text widget (not ~1,200
widgets), preset rendering is lazy and cached, search rebuilds are debounced,
the step editor uses native Tk widgets, hidden views are unmapped, OCR is
initialised off the UI thread only when Bounty is enabled, and transitions
animate a small accent line instead of forcing full layout passes.

Missing Python packages are installed automatically on source runs
(`requirements.txt`). The PyInstaller exe bundles them, including the
self-contained RapidOCR engine used for bounty OCR.

## License

MIT (c) 2026 Gorianne. Third-party notices are in `THIRD_PARTY_LICENSES.txt`.
The About tab carries the signature, version and license summary.

## Notes

- Presets are starter templates with estimated delays - tune them per ping.
- `SAnc` is Shark Anchor, `SA` is Sanguine Art, `GH` is Godhuman.
- The Presets tab never auto-runs anything; loading only prepares a macro.
- CAM presets need manual camera/aim input and warn before running.
