# Gorianne's PvP Macro v3.1.0

Blox Fruits PvP macro for the Gorianne community.

## Highlights

- 89 searchable PvP presets with weapon-slot loading (1 melee, 2 fruit, 3 sword, 4 gun)
- Optional Bounty OCR with +X / -X, session total, sparkline and confidence threshold
- Favorites, recents and your own saved presets (export / import)
- Roblox-only active-window guard, chat auto-pause, F10 pause, F12 kill switch
- Automatic stuck-key watchdog, trigger-conflict repair, held-key release
- Dark dashboard UI with icon rail, quick search and beginner help markers
- Portable config next to the exe, atomic saves, crash log, single instance

## Reality check

Nothing here is guaranteed to land every time. Combo timings are starting estimates:
your ping, lag spikes, server performance and the opponent's Instinct all change the
result. If a skill drops or the combo whiffs, tune the waits 25 ms at a time - and
don't expect every combo to work on a bad connection. This is a macro helper, not a
frame-perfect exploit.

## Requirements

- Windows 10/11
- Runs as administrator (needed to send input to an elevated Roblox)

## Install

Download the exe from the Releases page and run it (accept the UAC prompt).
The app creates `macros.json` next to the exe on first run.

## Run from source

```bat
pip install -r requirements.txt
python macro_hub.py
```

## Community

- Discord: https://discord.gg/cDQTRkpeJ
- YouTube: https://www.youtube.com/@Gorianne

## License

MIT (c) 2026 Gorianne. Third-party notices in THIRD_PARTY_LICENSES.txt.
Not affiliated with Roblox Corporation.
