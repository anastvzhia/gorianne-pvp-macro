"""
Preset library for Gorianne's PvP Macro.

Pure-Python (stdlib only) search, highlighting and step parsing for the
bundled Blox Fruits PvP presets. The GUI imports this module; keeping it
separate makes it easy to run the self-tests without opening a window.
"""
import re

# ============================================================
# ALIASES / CANONICAL NAMES
# ============================================================
# single token or phrase -> canonical phrase
ALIASES = {
    "gh": "godhuman",
    "db": "dark blade",
    "sa": "sanguine art",
    "sanc": "shark anchor",
    "cdk": "cursed dual katana",
    "ec": "electric claw",
    "gb": "gravity blade",
    "st": "spikey trident",
    "sg": "skull guitar",
    "ttk": "true triple katana",
    "dd": "dark dagger",
    "mb": "midnight blade",
    "vb": "venom bow",
    "dt": "dragon talon",
    "dragontalon": "dragon talon",
    "dragontrident": "dragon trident",
    "waterkungfu": "water kung fu",
    "trex": "t rex",
    "acidum": "acidum rifle",
    "sanguine": "sanguine art",
    "claw": "electric claw",
    "flashstep": "flash step",
    "godhuman": "godhuman",
    "god human": "godhuman",
    "sharkman karate": "sharkman",
}

ENTITY_PHRASES = [
    "dark blade", "sanguine art", "electric claw", "cursed dual katana",
    "gravity blade", "spikey trident", "shark anchor", "true triple katana",
    "skull guitar", "venom bow", "midnight blade", "dark dagger",
    "dragon talon", "dragon trident", "dragon fruit", "dark fruit",
    "water kung fu", "flash step", "t rex", "acidum rifle", "sharkman",
    "cyborg v3",
]

TAG_PHRASES = [
    "fruit main", "fruit stats", "sword main", "sword stats", "low ping",
    "mobile friendly", "one shot", "energy core", "human v3 v4", "ghoul v3",
    "shark v4",
]

QUERY_PHRASES = {}
for _p in ENTITY_PHRASES + TAG_PHRASES:
    QUERY_PHRASES[_p] = ALIASES.get(_p, _p)
for _k, _v in ALIASES.items():
    if " " in _k:
        QUERY_PHRASES[_k] = _v

# Abbreviations used for alias-aware highlighting.
ABBREV_BY_CANON = {
    "godhuman": ["GH"],
    "dark blade": ["DB"],
    "sanguine art": ["SA"],
    "shark anchor": ["SAnc"],
    "cursed dual katana": ["CDK"],
    "electric claw": ["EC"],
    "gravity blade": ["GB"],
    "spikey trident": ["ST"],
    "skull guitar": ["SG"],
    "true triple katana": ["TTK"],
    "dark dagger": ["DD"],
    "midnight blade": ["MB"],
    "venom bow": ["VB"],
    "dragon talon": ["DT", "DragonTalon"],
    "dragon trident": ["DragonTrident"],
    "water kung fu": ["WaterKungFu"],
    "t rex": ["T-Rex", "Trex"],
    "acidum rifle": ["Acidum"],
    "flash step": ["FlashStep"],
}

META_TAGS = {
    "sword main", "fruit main", "fruit stats", "sword stats", "one shot",
    "energy core", "awakened", "low ping", "mobile friendly", "likely broken",
    "human v3 v4", "angel", "ghoul v3", "shark v4",
}

CATEGORIES = {
    "A": "Dark Blade + Godhuman",
    "B": "Dark Blade + Sanguine Art",
    "C": "Cursed Dual Katana (CDK)",
    "D": "Portal combos (Update 30-safe)",
    "E": "Yama / Tushita / Electric Claw",
    "F": "Fruit-starter combos",
    "G": "Sword + Sanguine Art",
}

DIFFICULTIES = [
    "Very easy", "Easy", "Easy to medium", "Normal", "Medium",
    "Medium-hard", "Hard", "Unrated",
]

SLOT_LABELS = {"M": "Melee", "F": "Fruit", "S": "Sword", "G": "Gun"}

# Blox Fruits default weapon slots: 1 melee, 2 fruit, 3 sword, 4 gun.
SLOT_SWITCH = {
    "M": ("1", "Melee"),
    "F": ("2", "Fruit"),
    "S": ("3", "Sword"),
    "G": ("4", "Gun"),
}

STUN_SOURCES = [
    "Rumble-X (300 ms)",
    "Dark-C (hold 350 ms \u2192 100 ms)",
    "Ice-C (350 ms)",
    "Lightning-X (300 ms)",
]

STUN_MAP = {
    "Rumble-X (300 ms)": {"key": "x", "hold_ms": 0, "delay_after_ms": 300},
    "Dark-C (hold 350 ms \u2192 100 ms)": {"key": "c", "hold_ms": 350, "delay_after_ms": 100},
    "Ice-C (350 ms)": {"key": "c", "hold_ms": 0, "delay_after_ms": 350},
    "Lightning-X (300 ms)": {"key": "x", "hold_ms": 0, "delay_after_ms": 300},
}


def normalize(text):
    s = str(text or "").lower()
    s = s.replace("\u2192", " ").replace("\u00d7", " ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


_CANON_PHRASES = None


def _canon_phrases():
    global _CANON_PHRASES
    if _CANON_PHRASES is None:
        items = dict(ALIASES)
        for p in ENTITY_PHRASES + TAG_PHRASES:
            items.setdefault(p, p)
        _CANON_PHRASES = sorted(items.items(), key=lambda kv: len(kv[0].split()), reverse=True)
    return _CANON_PHRASES


def canonicalize(text):
    """Expand known aliases to canonical names, longest phrase first."""
    words = normalize(text).split()
    out = []
    i = 0
    while i < len(words):
        matched = False
        for phrase, canonical in _canon_phrases():
            pw = phrase.split()
            if words[i:i + len(pw)] == pw:
                out.extend(canonical.split())
                i += len(pw)
                matched = True
                break
        if not matched:
            out.append(words[i])
            i += 1
    return " ".join(out)


# ============================================================
# SEARCH
# ============================================================
class PresetSearch:
    def __init__(self, presets):
        self.presets = list(presets)
        self.entries = []
        for p in self.presets:
            fields = {
                "name": canonicalize(p.get("name", "")),
                "difficulty": normalize(p.get("difficulty", "")),
                "tags": " ".join(canonicalize(t) for t in p.get("tags", [])),
                "moves": canonicalize(p.get("seq", "")),
            }
            self.entries.append({"preset": p, "fields": fields})

    # ---------- query parsing ----------
    def parse_query(self, query):
        words = normalize(query).split()
        units = []
        i = 0
        phrases = sorted(QUERY_PHRASES.items(), key=lambda kv: len(kv[0].split()), reverse=True)
        while i < len(words):
            matched = False
            for phrase, canonical in phrases:
                pw = phrase.split()
                if words[i:i + len(pw)] == pw:
                    units.append({"type": "phrase", "canonical": canonical, "raw": phrase})
                    i += len(pw)
                    matched = True
                    break
            if matched:
                continue
            w = words[i]
            if w in ALIASES and " " not in w:
                units.append({"type": "phrase", "canonical": ALIASES[w], "raw": w})
            else:
                units.append({"type": "token", "token": w})
            i += 1
        return units

    @staticmethod
    def unit_matches(unit, padded_text):
        if unit["type"] == "phrase":
            return (" " + unit["canonical"] + " ") in padded_text
        tok = unit["token"]
        for w in padded_text.split():
            if w == tok:
                return True
            if len(tok) >= 3 and w.startswith(tok):
                return True
        return False

    @staticmethod
    def _field_matches(unit, text):
        return PresetSearch.unit_matches(unit, " " + text + " ")

    # ---------- filtering ----------
    def search(self, query="", category=None, difficulty=None, no_cam=False, show_broken=False):
        units = self.parse_query(query)
        qnorm = normalize(query)
        results = []

        for entry in self.entries:
            p = entry["preset"]
            if p.get("likely_broken") and not show_broken:
                continue
            if category and p.get("category") != category:
                continue
            if difficulty and p.get("difficulty") != difficulty:
                continue
            if no_cam and p.get("cam"):
                continue

            fields = entry["fields"]
            match_fields = {}
            ok = True
            for unit in units:
                hits = [f for f in ("name", "tags", "moves", "difficulty")
                        if self._field_matches(unit, fields[f])]
                if not hits:
                    ok = False
                    break
                match_fields[id(unit)] = hits
            if not ok:
                continue

            score = 0
            raw_name = normalize(p.get("name", ""))
            if qnorm:
                if raw_name == qnorm:
                    score += 100
                elif raw_name.startswith(qnorm):
                    score += 60
                elif qnorm in raw_name:
                    score += 40

            only_name_or_tags = True
            for unit in units:
                hits = match_fields.get(id(unit), [])
                for f in hits:
                    score += {"name": 12, "tags": 8, "moves": 4, "difficulty": 2}[f]
                if not ("name" in hits or "tags" in hits):
                    only_name_or_tags = False
            if qnorm and only_name_or_tags and units:
                score += 10

            results.append({"preset": p, "score": score, "match_fields": match_fields})

        results.sort(key=lambda r: (-r["score"], r["preset"].get("id", 0)))
        return results

    def category_counts(self, query="", difficulty=None, no_cam=False, show_broken=False):
        counts = {"All": 0}
        for r in self.search(query, None, difficulty, no_cam, show_broken):
            counts["All"] += 1
            c = r["preset"].get("category")
            counts[c] = counts.get(c, 0) + 1
        return counts

    def related_tags(self, results, units, limit=8):
        counts = {}
        meta = {normalize(t) for t in META_TAGS}
        for r in results:
            for tag in r["preset"].get("tags", []):
                if normalize(tag) in meta:
                    continue
                canon = canonicalize(tag)
                consumed = any(self.unit_matches(u, " " + canon + " ") for u in units)
                if consumed:
                    continue
                counts[tag] = counts.get(tag, 0) + 1
        ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))
        return ordered[:limit]


# ============================================================
# HIGHLIGHTING
# ============================================================
def highlight_spans(text, units):
    text = str(text or "")
    spans = []
    for unit in units:
        if unit["type"] == "phrase":
            patterns = [unit["canonical"]] + ABBREV_BY_CANON.get(unit["canonical"], [])
            for pat in patterns:
                words = pat.split()
                rx = r"\b" + r"[\s\-_]*".join(re.escape(w) for w in words) + r"\b"
                for m in re.finditer(rx, text, re.IGNORECASE):
                    spans.append((m.start(), m.end()))
        else:
            tok = unit["token"]
            for m in re.finditer(r"[A-Za-z0-9]+", text):
                w = m.group(0).lower()
                if w == tok:
                    spans.append((m.start(), m.end()))
                elif len(tok) >= 3 and w.startswith(tok):
                    spans.append((m.start(), m.start() + len(tok)))

    spans.sort()
    merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged


def split_highlight(text, units):
    """Returns [(segment_text, highlighted_bool), ...]."""
    text = str(text or "")
    spans = highlight_spans(text, units)
    if not spans:
        return [(text, False)]
    out = []
    pos = 0
    for s, e in spans:
        if s > pos:
            out.append((text[pos:s], False))
        out.append((text[s:e], True))
        pos = e
    if pos < len(text):
        out.append((text[pos:], False))
    return out


# ============================================================
# STEP PARSING
# ============================================================
_MOVE_RE = re.compile(
    r"^(?P<entity>[A-Za-z][A-Za-z0-9]*(?:[ -][A-Za-z0-9]+)*?)-(?P<key>[A-Za-z0-9]+)"
    r"(?P<paren>\([^)]*\))?(?:\s+(?P<wait>\d+))?$"
)


def _hold_from_paren(paren):
    """Returns (input_kind, hold_ms). input_kind: tap / hold / hold_unspecified."""
    if not paren:
        return "tap", None
    inner = paren.strip("() ").strip().lower()
    if inner == "t":
        return "tap", None
    m = re.search(r"h\s*(\d+)", inner)
    if m:
        return "hold", int(m.group(1))
    if inner.startswith("h") or "hold" in inner:
        return "hold_unspecified", None
    return "tap", None


def _new_step(kind, raw, slot=None, **kw):
    st = {
        "kind": kind, "raw": raw, "slot": slot,
        "move": "", "key": "", "input": "tap", "hold_ms": None,
        "wait_ms": None, "repeat": 1, "spacing_ms": 0, "note": "",
    }
    st.update(kw)
    return st


def parse_steps(seq):
    """Parse the SEQ notation into a list of step dicts."""
    parts = [p.strip() for p in re.split("\u2192", str(seq or "")) if p.strip()]
    steps = []
    slot = None  # letter M/F/S/G

    for part in parts:
        m = re.match(r"^\[(\w)\]\s*(.*)$", part)
        if m:
            slot = m.group(1).upper()
            part = m.group(2).strip()

        low = part.lower()

        # standalone wait
        m = re.match(r"^wait\s+(\d+)$", low)
        if m:
            steps.append(_new_step("wait", part, slot, wait_ms=int(m.group(1))))
            continue

        # jump repeats
        m = re.match(r"^jump(?:\s*(?:\u00d7|x)\s*(\d+))?(?:\s*\((\d+)\s*each\))?$", low)
        if m:
            n = int(m.group(1) or 1)
            spacing = int(m.group(2) or 0)
            steps.append(_new_step("manual", part, slot,
                                   move="Jump" + (f" x{n}" if n > 1 else ""),
                                   note=(f"Jump x{n}, {spacing} ms apart" if n > 1 else "Jump"),
                                   spacing_ms=spacing, repeat=n))
            continue

        # dash back
        m = re.match(r"^dash-back(?:\s+(\d+))?$", low)
        if m:
            steps.append(_new_step("manual", part, slot, move="Dash back",
                                   wait_ms=int(m.group(1)) if m.group(1) else None,
                                   note="Dash backward"))
            continue

        # cyborg race
        m = re.match(r"^cyborg[-\s]?v3(?:\s+(\d+))?$", low)
        if m:
            steps.append(_new_step("race", part, slot, move="Cyborg V3",
                                   wait_ms=int(m.group(1)) if m.group(1) else None,
                                   note="Activate Cyborg V3 race skill"))
            continue

        # flash step
        m = re.match(r"^flash\s*step(?:\s+(\d+))?$", low)
        if m:
            steps.append(_new_step("manual", part, slot, move="Flash Step",
                                   wait_ms=int(m.group(1)) if m.group(1) else None))
            continue

        # M1 repeats (optional Control- prefix)
        m = re.match(r"^(control-)?m1\s*(?:\u00d7|x)\s*(\d+)(?:\s*\((\d+)\s*apart\))?$", low)
        if m:
            n = int(m.group(2))
            spacing = int(m.group(3) or 0)
            steps.append(_new_step("repeat", part, slot or "M",
                                   move=("Control-M1" if m.group(1) else "M1"),
                                   key="mouse:left", repeat=n, spacing_ms=spacing))
            continue

        # M1 spam
        m = re.match(r"^(.*?)\s*m1\s*spam$", low)
        if m:
            prefix = m.group(1).strip()
            steps.append(_new_step("spam", part, slot or "M",
                                   move=(prefix.upper() + " M1 spam").strip() if prefix else "M1 spam",
                                   note="Spam M1"))
            continue

        # plain M1
        if low == "m1":
            steps.append(_new_step("repeat", part, "M", move="M1", key="mouse:left", repeat=1))
            continue

        # stun placeholder
        m = re.match(r"^stun(?:\s+(\d+))?$", low)
        if m:
            steps.append(_new_step("stun", part, slot or "F", move="Stun",
                                   wait_ms=int(m.group(1)) if m.group(1) else 300))
            continue

        # generic move
        m = _MOVE_RE.match(part)
        if m:
            paren = m.group("paren") or ""
            input_kind, hold = _hold_from_paren(paren)
            wait = int(m.group("wait")) if m.group("wait") else None
            move = m.group("entity") + "-" + m.group("key") + paren
            steps.append(_new_step("move", part, slot, move=move,
                                   key=m.group("key").lower(), input=input_kind,
                                   hold_ms=hold, wait_ms=wait))
            continue

        # unknown - keep it as a manual step, never drop it
        steps.append(_new_step("manual", part, slot, move=part,
                               note="Unparsed step - handle manually"))

    return steps


def step_duration_ms(st):
    total = 0
    if st.get("hold_ms"):
        total += int(st["hold_ms"])
    if st.get("wait_ms"):
        total += int(st["wait_ms"])
    if st.get("repeat", 1) > 1 and st.get("spacing_ms"):
        total += (st["repeat"] - 1) * int(st["spacing_ms"])
    return total


def step_has_unspecified(st):
    return st.get("input") == "hold_unspecified" or (
        st.get("kind") in ("manual", "race", "spam") and st.get("wait_ms") is None)


def estimate_duration(steps, stun_source=None):
    total = 0
    unspecified = False
    for st in steps:
        if st.get("kind") == "stun" and stun_source in STUN_MAP:
            src = STUN_MAP[stun_source]
            total += int(src.get("hold_ms") or 0) + int(src.get("delay_after_ms") or 0)
            continue
        total += step_duration_ms(st)
        if step_has_unspecified(st):
            unspecified = True
    return total, unspecified


def display_move(st):
    if st.get("kind") == "wait":
        return f"Wait {st.get('wait_ms', 0)} ms"
    if st.get("kind") == "repeat":
        n = st.get("repeat", 1)
        sp = st.get("spacing_ms", 0)
        return f"{st.get('move')} x{n}" + (f", {sp} ms apart" if n > 1 and sp else "")
    if st.get("kind") == "spam":
        return st.get("move", "M1 spam")
    if st.get("kind") == "stun":
        return "Stun (chosen source)"
    return st.get("move", "")


def display_wait(st):
    if st.get("kind") == "wait":
        return "-"
    if st.get("kind") == "repeat" and st.get("repeat", 1) > 1:
        return f"{st.get('wait_ms')} ms" if st.get("wait_ms") is not None else "not specified"
    if st.get("wait_ms") is None:
        return "not specified"
    return f"{st.get('wait_ms')} ms"


def display_input(st):
    if st.get("kind") in ("wait", "manual", "race", "spam", "stun", "repeat"):
        return ""
    if st.get("input") == "hold" and st.get("hold_ms"):
        return f"hold {st['hold_ms']} ms"
    if st.get("input") == "hold_unspecified":
        return "hold - duration not specified"
    return "tap"


def steps_to_macro_steps(steps, stun_source=None, include_slots=True):
    """Convert parsed preset steps to macro step dicts (key/hold/delay/jitter/note).

    include_slots inserts the weapon switch (1 melee, 2 fruit, 3 sword,
    4 gun) whenever the preset changes slot, with an 80 ms settle delay.
    """
    out = []
    current_slot = None
    for st in steps:
        slot = st.get("slot")
        if include_slots and slot in SLOT_SWITCH and slot != current_slot:
            switch_key, switch_label = SLOT_SWITCH[slot]
            out.append({"key": switch_key, "hold_ms": 0, "delay_after_ms": 80,
                        "jitter_ms": 0,
                        "note": f"Equip {switch_label} (slot {switch_key})"})
            current_slot = slot

        kind = st.get("kind")
        note = ""
        if kind == "stun":
            src = STUN_MAP.get(stun_source or STUN_SOURCES[0])
            out.append({"key": src["key"], "hold_ms": src["hold_ms"],
                        "delay_after_ms": src["delay_after_ms"], "jitter_ms": 0,
                        "note": f"Stun source: {stun_source or STUN_SOURCES[0]} (assumes default skill keys)"})
            continue
        if kind == "wait":
            out.append({"key": "", "hold_ms": 0, "delay_after_ms": st.get("wait_ms") or 0,
                        "jitter_ms": 0, "note": "Wait"})
            continue
        if kind in ("manual", "race", "spam"):
            n = st.get("repeat", 1) or 1
            spacing = st.get("spacing_ms", 0) or 0
            if kind == "manual" and n > 1:
                for i in range(n):
                    out.append({"key": "", "hold_ms": 0,
                                "delay_after_ms": spacing if i < n - 1 else (st.get("wait_ms") or 0),
                                "jitter_ms": 0, "note": f"MANUAL: {st.get('move')} ({i + 1}/{n})"})
            else:
                out.append({"key": "", "hold_ms": 0,
                            "delay_after_ms": st.get("wait_ms") if st.get("wait_ms") is not None else 400,
                            "jitter_ms": 0,
                            "note": f"MANUAL: {st.get('move')}" + (f" - {st.get('note')}" if st.get("note") else "")})
            continue
        if kind == "repeat":
            n = max(1, st.get("repeat", 1))
            spacing = st.get("spacing_ms", 0) or 0
            for i in range(n):
                out.append({"key": st.get("key") or "mouse:left", "hold_ms": 0,
                            "delay_after_ms": spacing if i < n - 1 else (st.get("wait_ms") or 0),
                            "jitter_ms": 0, "note": ("M1" if i == 0 else "")})
            continue

        # normal move
        hold = st.get("hold_ms") or 0
        delay = st.get("wait_ms") or 0
        note = ""
        if st.get("input") == "hold_unspecified":
            note = "Hold duration not specified - tune it"
        out.append({"key": st.get("key", ""), "hold_ms": hold, "delay_after_ms": delay,
                    "jitter_ms": 0, "note": note})
    # the last loaded step should not invent a trailing wait
    if out:
        out[-1]["delay_after_ms"] = 0
    return out


def macro_duration_ms(macro_steps):
    total = 0
    for st in macro_steps:
        total += max(0, int(st.get("hold_ms", 0))) + max(0, int(st.get("delay_after_ms", 0)))
    return total
