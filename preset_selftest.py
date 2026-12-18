"""Runs the documented preset search checks without any GUI."""
import sys

from presets_data import PRESETS
from presets_library import (PresetSearch, STUN_SOURCES, estimate_duration, highlight_spans,
                             parse_steps, steps_to_macro_steps)

FAILS = []
PASSES = 0


def check(label, got, want):
    global PASSES
    if got == want:
        PASSES += 1
        print(f"[PASS] {label}")
    else:
        FAILS.append(label)
        print(f"[FAIL] {label}: got {got}, want {want}")


def ids(results):
    return [r["preset"]["id"] for r in results]


def main():
    s = PresetSearch(PRESETS)
    all_ids = sorted(p["id"] for p in PRESETS)
    expected_ids = list(range(1, 36)) + list(range(37, 91))
    check("preset count", len(PRESETS), 89)
    check("preset ids", all_ids, expected_ids)

    check("empty default", len(s.search()), 88)
    check("empty show broken", len(s.search(show_broken=True)), 89)
    check("no camera moves", len(s.search(no_cam=True)), 72)

    cases = [
        ("godhuman", 39), ("gh", 39), ("god human", 39), ("godh", 39),
        ("godhuman dark blade", 10),
        ("dark blade", 15), ("db", 15), ("dark-blade", 15),
        ("cdk", 19), ("ec", 9), ("ghost", 1),
        ("sa", 37), ("sanc", 3),
        ("trex", 3), ("t-rex", 3), ("t rex", 3),
        ("dark fruit", 9), ("dragon", 5), ("dragon talon", 2),
        ("dragon fruit", 2), ("flash step", 4), ("portal dark blade", 2),
        ("cyborg", 12),
    ]
    for query, want in cases:
        check(f"search '{query}'", len(s.search(query)), want)

    check("sa show broken", len(s.search("sa", show_broken=True)), 38)
    check("dark blade show broken", len(s.search("dark blade", show_broken=True)), 16)
    check("exclude #10 from godhuman", 10 not in ids(s.search("godhuman")), True)
    check("exclude #81 from godhuman", 81 not in ids(s.search("godhuman")), True)
    check("exclude #53 from dark blade", 53 not in ids(s.search("dark blade")), True)
    check("exclude #25 from sa", 25 not in ids(s.search("sa")), True)
    check("exclude #56 from sa", 56 not in ids(s.search("sa")), True)
    check("godhuman dark blade ids", sorted(ids(s.search("godhuman dark blade"))),
          [1, 2, 3, 4, 5, 6, 7, 8, 9, 57])
    check("sanc ids", sorted(ids(s.search("sanc"))), [25, 56, 86])
    check("ghost ids", ids(s.search("ghost")), [81])
    check("trex ids", sorted(ids(s.search("trex"))), [70, 71, 72])
    check("flash step ids", sorted(ids(s.search("flash step"))), [43, 52, 62, 87])
    check("portal dark blade ids", sorted(ids(s.search("portal dark blade"))), [13, 14])
    check("no results", len(s.search("zzzz")), 0)

    # related tags for the godhuman example
    results = s.search("godhuman")
    units = s.parse_query("godhuman")
    related = s.related_tags(results, units)
    print("godhuman related:", related)
    check("related includes Dark Blade", any(t == "Dark Blade" and n == 10 for t, n in related), True)

    # ---- step parsing / loading ----
    by_id = {p["id"]: p for p in PRESETS}

    loaded1 = steps_to_macro_steps(parse_steps(by_id[1]["seq"]), STUN_SOURCES[1])
    stun1 = next((s for s in loaded1 if s["hold_ms"] == 350), None)
    check("#1 dark-C stun", stun1 is not None and stun1["key"] == "c" and stun1["delay_after_ms"] == 100, True)
    check("#1 step count with slot switches", len(loaded1), 9)
    check("#1 melee switch uses 1", any(s["key"] == "1" and s["note"].startswith("Equip Melee") for s in loaded1), True)
    check("#1 fruit switch uses 2", any(s["key"] == "2" and s["note"].startswith("Equip Fruit") for s in loaded1), True)
    check("#1 sword switch uses 3", any(s["key"] == "3" and s["note"].startswith("Equip Sword") for s in loaded1), True)
    check("#1 last step no trailing wait", loaded1[-1]["delay_after_ms"], 0)

    parsed25 = parse_steps(by_id[25]["seq"])
    loaded25 = steps_to_macro_steps(parsed25, STUN_SOURCES[0])
    moves25 = [st for st in loaded25 if not st.get("note", "").startswith("Equip")]
    check("#25 step count", len(parsed25), 7)
    check("#25 loaded with slots", len(loaded25), 12)
    check("#25 waits", [st["delay_after_ms"] for st in moves25], [400, 1000, 300, 850, 400, 550, 0])
    check("#25 shark anchor hold", parsed25[2]["hold_ms"], 500)
    check("#25 duration", estimate_duration(parsed25)[0], 4000)

    # manual steps must survive
    p14 = parse_steps(by_id[14]["seq"])
    check("#14 jump repeat kept", any(st["kind"] == "manual" and st.get("repeat") == 2 for st in p14), True)
    p43 = parse_steps(by_id[43]["seq"])
    check("#43 cyborg kept", any(st["kind"] == "race" for st in p43), True)
    check("#43 flash step kept", any(st["move"] == "Flash Step" for st in p43), True)
    p68 = parse_steps(by_id[68]["seq"])
    check("#68 jump kept", any(st["move"].startswith("Jump") for st in p68), True)
    p87 = parse_steps(by_id[87]["seq"])
    check("#87 leading flash step kept", p87[0]["move"], "Flash Step")
    p17 = parse_steps(by_id[17]["seq"])
    check("#17 dash back kept", any(st["move"] == "Dash back" for st in p17), True)
    p20 = parse_steps(by_id[20]["seq"])
    _, unspec = estimate_duration(p20)
    check("#20 unspecified hold flagged", unspec, True)

    # ---- highlight boundaries ----
    def spans(text, q):
        return highlight_spans(text, s.parse_query(q))
    check("highlight GH in move", bool(spans("GH-Z", "godhuman")), True)
    check("no highlight GH in Ghost", bool(spans("Ghost", "godhuman")), False)
    check("no highlight SA in SAnc", bool(spans("SAnc-Z", "sa")), False)
    check("highlight SA in move", bool(spans("SA-C", "sa")), True)
    check("no highlight Dark in Dark Fruit", bool(spans("Dark Fruit", "dark blade")), False)
    check("highlight whole dark blade", bool(spans("Dark Blade", "dark blade")), True)
    check("prefix highlight godh", spans("Godhuman", "godh"), [(0, 4)])

    print()
    print(f"RESULT: {PASSES} passed, {len(FAILS)} failed")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())



