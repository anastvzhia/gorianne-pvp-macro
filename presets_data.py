"""
Bundled Blox Fruits PvP presets (89 entries, IDs 1-35 and 37-90; #36 is an
advisory in the cheat-sheet, not a combo).

Fields:
  id, name, category (A-G), difficulty, cam (None or manual-aim text),
  tags (canonical strings), seq (SEQ notation), note, likely_broken,
  extension (optional dict for #57).
"""

PRESETS = []


def P(pid, name, category, difficulty, cam, tags, seq, note="",
      broken=False, extension=None):
    PRESETS.append({
        "id": pid,
        "name": name,
        "category": category,
        "difficulty": difficulty,
        "cam": cam,
        "tags": list(tags),
        "seq": seq,
        "note": note,
        "likely_broken": broken,
        "extension": extension,
    })


# ------------------------------------------------------------------
# Category A - Dark Blade + Godhuman (#1-#10)
# ------------------------------------------------------------------
P(1, "The 2-second classic", "A", "Easy", None,
  ["Dark Blade", "Godhuman", "Stun", "Sword main"],
  "[F] Stun 300 \u2192 [S] DB-Z 220 \u2192 [M] GH-X(t) 350 \u2192 GH-C(t) 400 \u2192 [S] DB-X",
  "Easy, sword main. One source says it can be done in about 2 seconds.")

P(2, "Dark C opener", "A", "Easy", None,
  ["Dark Fruit", "Dark Blade", "Godhuman", "Sword main"],
  "[F] Dark-C(h350) 100 \u2192 [S] DB-Z 220 \u2192 [M] GH-X(t) 350 \u2192 GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] DB-X",
  "Easy, sword main, made by IPlayRoblox72.")

P(3, "DB X, then Z, then GH Z, then X", "A", "Easy", None,
  ["Dark Blade", "Godhuman", "Stun"],
  "[F] Stun 300 \u2192 [S] DB-X(t) 250 \u2192 DB-Z 220 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t)",
  "The wiki notes the only hard part is landing Godhuman Z after Dark Blade X. "
  "If GH Z whiffs, try raising the DB-X wait to 300-350. The beginner version of this "
  "chain is rated easy, but it can be countered and the final GH X is easy to dodge. "
  "For the Z-then-X order, swap DB-X and DB-Z.")

P(4, "Stun, GH X, then DB, then GH Z and C", "A", "Medium", None,
  ["Dark Blade", "Godhuman", "Stun"],
  "[F] Stun 300 \u2192 [M] GH-X(t) 350 \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 [M] GH-Z 850 \u2192 GH-C(t)",
  "Medium difficulty, described as insanely fast.")

P(5, "Rumble + Kabucha (YaKaida)", "A", "Easy", None,
  ["Rumble", "Kabucha", "Godhuman", "Dark Blade", "One-shot"],
  "[F] Rumble-X 300 \u2192 [M] GH-Z 850 \u2192 GH-X(t) 350 \u2192 [S] DB-Z 220 \u2192 [G] Kabucha-X 220 \u2192 [S] DB-X",
  "Easy, listed as a one-shot combo.")

P(6, "Venom Bow one-shot", "A", "Medium", None,
  ["Dark Fruit", "Venom Bow", "Dark Blade", "Godhuman", "One-shot"],
  "[F] Dark-C(h350) 100 \u2192 [G] VB-Z 300 \u2192 VB-X 300 \u2192 [S] DB-Z 220 \u2192 [M] GH-X(t) 350 \u2192 GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] DB-X 250 \u2192 [F] Dark-X(h350)",
  "Medium, with one-shot claims against Shark and 30M bounty. It repeats by spamming Dark skills for stun.")

P(7, "The OG Dark + Venom Bow + DB + GH", "A", "Medium-hard", None,
  ["Dark Fruit", "Dark Blade", "Venom Bow", "Godhuman", "Awakened"],
  "[F] Dark-C(h350) 100 \u2192 [S] DB-X 250 \u2192 DB-Z 220 \u2192 [G] VB-X 300 \u2192 [M] GH-X(t) 350 \u2192 GH-C(t) 400 \u2192 GH-Z",
  "Medium-hard. It wants awakened Dark and enchants.")

P(8, "Rumble + Energy Core", "A", "Easy to medium", None,
  ["Rumble", "Cyborg V3", "Energy Core", "Dark Blade", "Godhuman"],
  "[F] Rumble-X 300 \u2192 Cyborg V3 150 \u2192 [S] DB-Z 220 \u2192 [M] GH-X(t) 350 \u2192 GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] DB-X",
  "Easy to medium, described as one of the most common Rumble combos. The Energy Core helps break Instinct.")

P(9, "Rumble hard mode", "A", "Hard", None,
  ["Rumble", "Cyborg V3", "Dark Blade", "Kabucha", "Godhuman"],
  "[F] Rumble-X 300 \u2192 Cyborg V3 150 \u2192 [S] DB-Z 220 \u2192 [G] Kabucha-X 220 \u2192 [S] DB-X 250 \u2192 [F] Rumble-F 200 \u2192 [M] GH-C(t) 400 \u2192 [F] Rumble-F 200 \u2192 [M] GH-Z 850 \u2192 GH-X(t)",
  "Hard. It's fast and hard to pick up, but it does great damage.")

P(10, "Buddha spam combo", "A", "Easy", None,
  ["Buddha", "Skull Guitar", "Dark Blade", "M1", "Sanguine Art"],
  "[F] Buddha-Z 600 \u2192 [G] SG-X 300 \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 M1 \u00d76 (120 apart) \u2192 [M] SA-C 450 \u2192 SA-X",
  "Easy, made for low-skill PvPers. The six M1s are melee hits.")

# ------------------------------------------------------------------
# Category B - Dark Blade + Sanguine Art (#11-#15)
# ------------------------------------------------------------------
P(11, "Stun \u2192 DB \u2192 SA", "B", "Medium-hard", None,
  ["Dark Blade", "Sanguine Art", "Stun", "Low ping", "Human V3/V4"],
  "[F] Stun 300 \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 SA-X",
  "Medium-hard. It needs low ping and works best with Human V3/V4.")

P(12, "Ice variant", "B", "Easy", None,
  ["Ice", "Dark Blade", "Sanguine Art"],
  "[F] Ice-C 350 \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 [M] SA-C 450 \u2192 [F] Ice-V 450 \u2192 Ice-Z 400 \u2192 [M] SA-X 450 \u2192 SA-Z",
  "Easy, tested on a player.")

P(13, "Portal opener", "B", "Medium-hard", "look up during Portal Z",
  ["Portal", "Dark Blade", "Sanguine Art"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 SA-X",
  "Medium-hard and hard to hit. CAM: look up during Portal Z.")

P(14, "Portal / Sanguine / DB short route", "B", "Easy to medium", None,
  ["Portal", "Sanguine Art", "Dark Blade", "Sword main", "Cyborg V3"],
  "[F] Portal-X 400 \u2192 [M] SA-C 450 \u2192 [F] Portal-Z 1000 \u2192 jump \u00d72 (150 each) \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 [M] SA-X 450 \u2192 SA-Z",
  "Medium-easy, sword main. Cyborg V3 is recommended. SA C goes first on purpose, "
  "because Portal Z's final hit no longer breaks Instinct.")

P(15, "Portal mega-combo (likely broken)", "B", "Medium-hard", None,
  ["Portal", "Skull Guitar", "Dark Blade", "Sanguine Art", "Likely broken"],
  "[F] Portal-V(exit) 600 \u2192 [G] SG-X 300 \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 [F] Portal-Z 1000 \u2192 Portal-V 600 \u2192 [G] SG-X 300 \u2192 [M] SA-Z 800 \u2192 [F] Portal-Z 1000 \u2192 Portal-V 600 \u2192 wait 2500 \u2192 [M] SA-C 450 \u2192 [S] DB-Z 220 \u2192 DB-X 250 \u2192 [M] SA-Z 800 \u2192 SA-X",
  "Listed as a medium-hard overkill combo that counters Shark and Cyborg V3/V4. "
  "The repeated Portal V exits are exactly what Update 24 broke, so I'd skip it. "
  "Hidden by default behind the Show likely broken toggle.", broken=True)

# ------------------------------------------------------------------
# Category C - Cursed Dual Katana (CDK) (#16-#24)
# ------------------------------------------------------------------
P(16, "CDK \u2192 Godhuman (basic)", "C", "Easy", None,
  ["Cursed Dual Katana", "Godhuman", "Stun"],
  "[F] Stun 300 \u2192 [S] CDK-Z(h1000) 120 \u2192 CDK-X 450 \u2192 [M] GH-Z 850 \u2192 GH-X(t) 350 \u2192 GH-C(t)",
  "Easy: stun, CDK Z, CDK X, then Godhuman Z, X, C.")

P(17, "CDK \u2192 SA finisher", "C", "Easy", None,
  ["Cursed Dual Katana", "Sanguine Art", "Stun"],
  "[F] Stun 300 \u2192 [S] CDK-Z(h1000) 120 \u2192 CDK-X 450 \u2192 dash-back 250 \u2192 [M] SA-Z 800 \u2192 SA-X 450 \u2192 SA-C",
  "Easy. A held CDK Z, then CDK X, a backward dash, then Sanguine Art.")

P(18, "Portal + CDK + SA", "C", "Easy", "look back after CDK X",
  ["Portal", "Cursed Dual Katana", "Sanguine Art"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] CDK-Z(h1000) 120 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 [S] CDK-X 450 \u2192 [M] SA-X",
  "Rated easy. CAM: look back after CDK X.")

P(19, "Stun \u2192 SA Z \u2192 CDK \u2192 SA C, X (one-shot)", "C", "Easy to medium", None,
  ["Sanguine Art", "Cursed Dual Katana", "Stun", "Sword main", "One-shot"],
  "[F] Stun 300 \u2192 [M] SA-Z 800 \u2192 [S] CDK-X 450 \u2192 CDK-Z(h900) 120 \u2192 [M] SA-C 450 \u2192 SA-X",
  "Easy to medium, sword main, listed as a one-shot against 30M+ and Shark V4.")

P(20, "SA first, then CDK", "C", "Medium", None,
  ["Sanguine Art", "Cursed Dual Katana", "Human V3/V4"],
  "[M] SA-C 450 \u2192 SA-Z 800 \u2192 SA-X 450 \u2192 [S] CDK-X 450 \u2192 wait 400 \u2192 CDK-Z(h)",
  "Medium. After CDK X you wait for the target to come to you, then hold Z. Listed at "
  "nearly 30k damage with accessories and Human V3/V4. The source does not give a hold "
  "duration for the final CDK-Z; the timing table lists CDK-Z hold as h1000 then 120 as a starting point.")

P(21, "CDK X held \u2192 SA \u2192 CDK Z \u2192 Skull Guitar", "C", "Easy to medium", "aim backwards after CDK X",
  ["Cursed Dual Katana", "Sanguine Art", "Skull Guitar"],
  "[S] CDK-X(h500) 450 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 [S] CDK-Z(h900) 120 \u2192 [M] SA-X 450 \u2192 [G] SG-Z",
  "Easy to medium. SA Z is a little hard to hit and must be aimed backwards after CDK X. "
  "CAM: aim backwards after CDK X.")

P(22, "Portal Z \u2192 CDK \u2192 SA", "C", "Easy to medium", None,
  ["Portal", "Cursed Dual Katana", "Sanguine Art"],
  "[F] Portal-Z 1000 \u2192 [S] CDK-X 450 \u2192 CDK-Z(h900) 120 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 SA-X",
  "Easy to medium.")

P(23, "GH C held \u2192 CDK \u2192 Portal \u2192 GH (Wemmbuuu one-shot)", "C", "Easy", None,
  ["Godhuman", "Cursed Dual Katana", "Portal", "One-shot"],
  "[M] GH-C(h500) 900 \u2192 [S] CDK-X 450 \u2192 CDK-Z(h900) 120 \u2192 [F] Portal-Z 1000 \u2192 [M] GH-Z 850 \u2192 GH-X(t)",
  "Rated easy. You just have to land Godhuman C.")

P(24, "Kabucha \u2192 CDK \u2192 SA \u2192 Rumble", "C", "Easy", "look back after CDK X",
  ["Kabucha", "Cursed Dual Katana", "Sanguine Art", "Rumble", "Sword main", "Fruit main"],
  "[G] Kabucha-X 220 \u2192 [S] CDK-Z(h1000) 120 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 [S] CDK-X 450 \u2192 [F] Rumble-X 300 \u2192 Rumble-C 450 \u2192 Rumble-V 500 \u2192 Rumble-Z 400 \u2192 [M] SA-X",
  "Easy, and works for sword or fruit mains. CAM: look back after CDK X.")

# ------------------------------------------------------------------
# Category D - Portal combos (Update 30-safe) (#25-#35)
# ------------------------------------------------------------------
P(25, "Portal \u2192 Shark Anchor \u2192 Godhuman (the current best easy one)", "D", "Very easy", None,
  ["Portal", "Shark Anchor", "Godhuman", "Sword main", "Cyborg V3", "Ghoul V3"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] SAnc-Z(h500) 300 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] SAnc-X 550 \u2192 [M] GH-X(t)",
  "Rated very easy, sword main. Aim Shark Anchor Z at the ground while holding it, and "
  "prefer Godhuman over Sanguine Art since it's easier to land. One version recommends "
  "Cyborg V3 because it can be Instinct-tricked, and it can loop with Ghoul V3.")

P(26, "Portal \u2192 Gravity Blade \u2192 Godhuman", "D", "Very easy", None,
  ["Portal", "Gravity Blade", "Godhuman", "Sword main"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] GB-Z 250 \u2192 GB-X 400 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t)",
  "Very easy, sword main.")

P(27, "Portal \u2192 Spikey Trident \u2192 Godhuman", "D", "Easy", None,
  ["Portal", "Godhuman", "Spikey Trident", "Sword main"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] ST-X 350 \u2192 ST-Z 400 \u2192 [M] GH-X(t)",
  "Easy, sword main. Make sure Portal Z connects.")

P(28, "Portal + Gravity Blade + SA", "D", "Medium", None,
  ["Portal", "Gravity Blade", "Sanguine Art"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] GB-X 400 \u2192 GB-Z 250 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X",
  "Medium. The Sanguine Art part can be hard to land.")

P(29, "Portal + SA + Spikey Trident (fruit main)", "D", "Unrated", None,
  ["Portal", "Sanguine Art", "Spikey Trident", "Fruit main"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [M] SA-X 450 \u2192 [S] ST-X 350 \u2192 [M] SA-Z 800 \u2192 SA-C",
  "Fruit main. Needs quick movement and good aim.")

P(30, "Portal + TTK + SA", "D", "Medium", "look up on SA Z",
  ["Portal", "True Triple Katana", "Sanguine Art", "Sword main", "Cyborg V3", "Angel"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] TTK-X 500 \u2192 [M] SA-Z 800 \u2192 [S] TTK-Z 400 \u2192 [M] SA-C 450 \u2192 SA-X",
  "Medium, sword main. Cyborg or Angel is the suggested race, and it can be Instinct-tricked "
  "on SA Z. The TTK waits are my guesses, since I found no timing data for True Triple Katana. "
  "CAM: look up on SA Z.")

P(31, "Portal + CDK + Godhuman or SA", "D", "Easy to medium", "turn after CDK X",
  ["Portal", "Cursed Dual Katana", "Godhuman", "Cyborg V3"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] CDK-Z(h1000) 120 \u2192 CDK-X 450 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t)",
  "Easy to medium. The Cyborg race skill is recommended before the GH/SA Z. CAM: turn after CDK X. "
  "The sequence shown uses Godhuman; SA is the alternative named in the title, so the preset is "
  "still findable when searching SA or Sanguine Art.")

P(32, "Portal + Tushita + Electric Claw", "D", "Easy", "aim up on Tushita X",
  ["Portal", "Tushita", "Electric Claw", "Sword main"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] Tushita-Z(h700) 120 \u2192 [M] EC-X 500 \u2192 EC-C 550 \u2192 [S] Tushita-X",
  "Easy, sword main. It does not work against Shark V4. CAM: aim up on Tushita X.")

P(33, "Portal + EC + TTK", "D", "Easy", None,
  ["Portal", "Electric Claw", "True Triple Katana", "Sword main"],
  "[F] Portal-Z 1000 \u2192 [M] EC-Z(t) 450 \u2192 [S] TTK-Z 400 \u2192 [M] EC-X 500 \u2192 [S] TTK-X 500 \u2192 [M] EC-C",
  "Easy, sword main. The TTK waits are my guesses.")

P(34, "Portal + EC + CDK one-shot", "D", "Easy to medium", "aim up on CDK Z",
  ["Portal", "Electric Claw", "Cursed Dual Katana", "One-shot"],
  "[F] Portal-Z 1000 \u2192 [M] EC-Z(h700) 150 \u2192 EC-X 500 \u2192 EC-C 550 \u2192 [S] CDK-Z(h900) 120 \u2192 CDK-X",
  "Easy to medium one-shot. CAM: aim up on CDK Z.")

P(35, "Portal + Dark Dagger", "D", "Easy to medium", "look up on GH C",
  ["Godhuman", "Dark Dagger", "Portal"],
  "[M] GH-Z 850 \u2192 [S] DD-X 300 \u2192 DD-Z 300 \u2192 [F] Portal-F 300 \u2192 Portal-Z 900 \u2192 [M] GH-C(t)",
  "Easy to medium. You wait for the enemy to be knocked back before using Portal Z. "
  "The Dark Dagger waits are my guesses. CAM: look up on GH C. (The Portal Z wait is "
  "'wait for the knockback, about 900' in the source.)")

# ------------------------------------------------------------------
# Category E - Yama / Tushita / Electric Claw (#37-#51)
# ------------------------------------------------------------------
P(37, "EC C \u2192 Yama X \u2192 Portal Z", "E", "Easy", "look up, then down",
  ["Electric Claw", "Yama", "Portal", "Sword main"],
  "[M] EC-C 550 \u2192 [S] Yama-X 450 \u2192 [F] Portal-Z 1000 \u2192 [M] EC-Z(t) 450 \u2192 [S] Yama-Z 450 \u2192 [M] EC-X",
  "Easy, sword main. CAM: look up, then down.")

P(38, "EC C \u2192 Yama X \u2192 Yama Z \u2192 EC", "E", "Easy", "look up, then down",
  ["Electric Claw", "Yama"],
  "[M] EC-C 550 \u2192 [S] Yama-X 450 \u2192 Yama-Z 450 \u2192 [M] EC-Z(t) 450 \u2192 EC-X",
  "Easy. CAM: look up, then down.")

P(39, "Stun \u2192 full EC \u2192 Tushita", "E", "Easy", None,
  ["Stun", "Electric Claw", "Tushita", "Sword main"],
  "[F] Stun 300 \u2192 [M] EC-Z(t) 450 \u2192 EC-X 500 \u2192 EC-C 550 \u2192 [S] Tushita-Z(h700) 120 \u2192 Tushita-X",
  "Easy, sword main.")

P(40, "Awakened Dark \u2192 EC \u2192 Tushita", "E", "Unrated", "turn around, then up",
  ["Dark Fruit", "Electric Claw", "Tushita", "Awakened"],
  "[F] Dark-C(h350) 100 \u2192 Dark-X(h350) 100 \u2192 [M] EC-Z(h700) 150 \u2192 [S] Tushita-Z(h700) 120 \u2192 [M] EC-X 500 \u2192 EC-C 550 \u2192 [S] Tushita-X",
  "Needs a fully awakened Dark. CAM: turn around, then up.")

P(41, "EC C \u2192 EC Z \u2192 Tushita", "E", "Normal", "look up, then down",
  ["Electric Claw", "Tushita"],
  "[M] EC-C 550 \u2192 EC-Z(t) 450 \u2192 [S] Tushita-Z(h700) 120 \u2192 Tushita-X 500 \u2192 [M] EC-X",
  "Rated normal. You have to be fast. CAM: look up, then down.")

P(42, "Portal Z \u2192 GH \u2192 Tushita", "E", "Hard", None,
  ["Portal", "Godhuman", "Tushita"],
  "[F] Portal-Z 1000 \u2192 [M] GH-Z 850 \u2192 [S] Tushita-Z(h700) 120 \u2192 Tushita-X 500 \u2192 [M] GH-C(t) 400 \u2192 GH-X(t)",
  "Hard. Portal Z is optional, but you need another way to land Godhuman Z.")

P(43, "Cyborg V3 \u2192 Tushita \u2192 Flash Step \u2192 GH", "E", "Normal", None,
  ["Cyborg V3", "Tushita", "Flash Step", "Godhuman"],
  "Cyborg-V3 150 \u2192 [S] Tushita-Z(h700) 120 \u2192 Flash Step 150 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] Tushita-X",
  "Rated normal and recommended for lower-skill players. This has to finish inside the "
  "Cyborg V3 window of about 6.5 s.")

P(44, "Portal X + Tushita + SA", "E", "Easy", None,
  ["Portal", "Tushita", "Sanguine Art", "One-shot", "Energy Core"],
  "[F] Portal-X 400 \u2192 [S] Tushita-Z(h700) 120 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 [S] Tushita-X",
  "Easy one-shot. It can be hard to match up Tushita Z, and the Energy Core adds damage.")

P(45, "Tushita + SA", "E", "Easy", "look back for SA X",
  ["Tushita", "Sanguine Art"],
  "[S] Tushita-Z(h700) 120 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 [S] Tushita-X 500 \u2192 [M] SA-X",
  "Easy. CAM: look back for SA X.")

P(46, "Rumble + Tushita + SA", "E", "Medium", None,
  ["Rumble", "Tushita", "Sanguine Art"],
  "[F] Rumble-X 300 \u2192 [S] Tushita-Z(h700) 120 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 [S] Tushita-X 500 \u2192 [M] SA-X",
  "Listed as medium.")

P(47, "Ice + GH + Tushita", "E", "Unrated", None,
  ["Ice", "Godhuman", "Tushita", "Sword main"],
  "[F] Ice-V 450 \u2192 [M] GH-Z 850 \u2192 [S] Tushita-Z(h700) 120 \u2192 [M] GH-C(t) 400 \u2192 GH-X(t) 350 \u2192 [S] Tushita-X",
  "Listed for sword mains.")

P(48, "Yama X \u2192 Godhuman", "E", "Easy", "look back fast",
  ["Yama", "Godhuman"],
  "[S] Yama-X 450 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t) 350 \u2192 [S] Yama-Z",
  "Easy. The look-back part has to be done fast. CAM: look back fast.")

P(49, "Ice + Kabucha + Yama + Godhuman", "E", "Unrated", None,
  ["Ice", "Kabucha", "Yama", "Godhuman", "Sword main"],
  "[F] Ice-V 450 \u2192 [G] Kabucha-X 220 \u2192 [S] Yama-Z 450 \u2192 Yama-X 450 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t)",
  "For sword mains.")

P(50, "Rumble C + Tushita + GH", "E", "Unrated", None,
  ["Rumble", "Tushita", "Godhuman", "Sword main", "Awakened"],
  "[F] Rumble-C(awakened) 450 \u2192 [S] Tushita-Z(h700) 120 \u2192 [M] GH-C(t) 400 \u2192 GH-Z 850 \u2192 [S] Tushita-X 500 \u2192 [M] GH-X(t)",
  "For sword mains. (Source writes Rumble-C(awakened) 450.)")

P(51, "Dough V \u2192 CDK \u2192 Cyborg \u2192 GH", "E", "Medium", None,
  ["Dough", "Cursed Dual Katana", "Cyborg V3", "Godhuman", "Sword main"],
  "[F] Dough-V 700 \u2192 [S] CDK-Z(h1000) 120 \u2192 Cyborg-V3 150 \u2192 CDK-X 450 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 [F] Dough-X 450 \u2192 [M] GH-X(t)",
  "Medium, sword main.")

# ------------------------------------------------------------------
# Category F - Fruit-starter combos (#52-#83)
# ------------------------------------------------------------------
P(52, "Dark starter \u2192 Sanguine Art", "F", "Easy to medium", None,
  ["Dark Fruit", "Sanguine Art", "Flash Step"],
  "[F] Dark-X(h350) 100 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 [F] Dark-Z 400 \u2192 Flash Step 150 \u2192 Dark-V",
  "Easy to medium, but it needs good aim.")

P(53, "Gravity Blade \u2192 Dark \u2192 SA", "F", "Easy to medium", None,
  ["Gravity Blade", "Dark Fruit", "Sanguine Art", "Sword main"],
  "[S] GB-Z 250 \u2192 GB-X 400 \u2192 [F] Dark-C(h350) 100 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X",
  "Easy to medium. A very easy sword-main combo.")

P(54, "Dark \u2192 Dark Dagger \u2192 Godhuman", "F", "Easy to medium", None,
  ["Dark Fruit", "Dark Dagger", "Godhuman", "One-shot"],
  "[F] Dark-C(h350) 100 \u2192 [S] DD-Z 300 \u2192 DD-X 300 \u2192 [M] GH-Z 850 \u2192 GH-X(t) 350 \u2192 GH-C(t)",
  "Easy to medium, described as a crazy one-shot. The Dark Dagger waits are my guesses.")

P(55, "Dark \u2192 Godhuman \u2192 Spikey Trident", "F", "Easy", None,
  ["Dark Fruit", "Godhuman", "Spikey Trident", "Fruit main", "One-shot"],
  "[F] Dark-X(h350) 100 \u2192 Dark-C(h350) 100 \u2192 Dark-Z 400 \u2192 [M] GH-C(t) 400 \u2192 [S] ST-X 350 \u2192 [M] GH-Z 850 \u2192 GH-X(t) 350 \u2192 [F] Dark-V",
  "Easy fruit-main one-shot. You need to be fast or the opponent can Instinct-trick.")

P(56, "Dark \u2192 GH \u2192 Shark Anchor \u2192 GH", "F", "Medium", None,
  ["Dark Fruit", "Godhuman", "Shark Anchor", "Sword main"],
  "[F] Dark-C(h350) 100 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] SAnc-X 550 \u2192 SAnc-Z(h500) 300 \u2192 [F] Dark-X(h350) 100 \u2192 [M] GH-Z 850 \u2192 GH-X(t)",
  "Medium, sword main.")

P(57, "Lightning \u2192 Dark Blade \u2192 Godhuman (OG sword-main)", "F", "Medium", None,
  ["Lightning", "Dark Blade", "Godhuman", "Sword main"],
  "[F] Lightning-X 300 \u2192 [S] DB-Z 220 \u2192 [M] GH-X(t) 350 \u2192 GH-Z 850 \u2192 GH-C(t) 400 \u2192 [S] DB-X",
  "Medium, the OG sword-main combo. You can extend it by casting Lightning Z at the "
  "cloud and continuing after a 2-4 second delay, which suits a macro: Lightning-Z \u2192 "
  "wait 3000 \u2192 resume.",
  extension={"seq": "[F] Lightning-Z 3000 \u2192 resume",
             "note": "Cast Lightning Z at the cloud, wait about 3000 ms (source says 2-4 s), then continue the combo."})

P(58, "Lightning \u2192 CDK \u2192 Dragon Talon", "F", "Easy to medium", None,
  ["Lightning", "Cursed Dual Katana", "Dragon Talon", "Fruit stats", "One-shot"],
  "[F] Lightning-X 300 \u2192 Lightning-C 350 \u2192 [S] CDK-Z(h1000) 120 \u2192 [M] DragonTalon-Z 400 \u2192 DragonTalon-X 400 \u2192 [F] Lightning-V 500 \u2192 [S] CDK-X",
  "Easy to medium one-shot, fruit stats. The Dragon Talon waits are my guesses.")

P(59, "Lightning \u2192 GH \u2192 CDK fast one-shot", "F", "Easy to medium", None,
  ["Lightning", "Godhuman", "Cursed Dual Katana", "Cyborg V3", "One-shot"],
  "[F] Lightning-X 300 \u2192 [M] GH-C(t) 400 \u2192 [S] CDK-X(t) 450 \u2192 [M] GH-Z 850 \u2192 [S] CDK-Z(h900) 120 \u2192 [F] Lightning-V 500 \u2192 Lightning-C 350 \u2192 [M] GH-X(t)",
  "Easy to medium, described as a very fast one-shot. Cyborg V3 during GH C tap is recommended.")

P(60, "Rumble + Koko + SA", "F", "Medium", "turn the camera fast after Koko Z to land Sanguine Art Z",
  ["Rumble", "Sanguine Art", "Koko", "Sword main"],
  "[F] Rumble-C 450 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 [S] Koko-X 400 \u2192 [F] Rumble-X 300 \u2192 [S] Koko-Z 400 \u2192 [M] SA-X",
  "Medium, sword main. Turn the camera fast after Koko Z to land Sanguine Art Z. "
  "The Koko waits are my guesses.")

P(61, "Kitsune \u2192 CDK \u2192 SA", "F", "Easy", None,
  ["Kitsune", "Cursed Dual Katana", "Sanguine Art", "One-shot"],
  "[F] Kitsune-C 450 \u2192 Kitsune-X 400 \u2192 [S] CDK-X 450 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 [F] Kitsune-F 300 \u2192 Kitsune-Z 300 \u2192 [M] SA-X",
  "Easy with one-shot potential. Kitsune C is the natural opener because it breaks Instinct on the initial hit.")

P(62, "Kitsune \u2192 CDK \u2192 wall \u2192 Dragon Talon", "F", "Easy to medium", None,
  ["Kitsune", "Cursed Dual Katana", "Dragon Talon", "Flash Step"],
  "[F] Kitsune-C 450 \u2192 Kitsune-X 400 \u2192 [S] CDK-X 450 \u2192 CDK-Z(h1000) 120 \u2192 [M] DragonTalon-Z 400 \u2192 DragonTalon-X 400 \u2192 Flash Step 150 \u2192 DragonTalon-C",
  "Easy to medium.")

P(63, "Kitsune, mobile-friendly (green Shift Lock)", "F", "Unrated", None,
  ["Kitsune", "Sharkman", "Rengoku", "Kabucha", "Fruit main", "Mobile friendly"],
  "[F] Kitsune-C 450 \u2192 Kitsune-X 400 \u2192 [M] Sharkman-X 400 \u2192 Sharkman-Z 400 \u2192 Sharkman-C 400 \u2192 [S] Rengoku-Z 400 \u2192 [G] Kabucha-X",
  "Fruit main, flagged as mobile friendly. The Sharkman and Rengoku waits are my guesses.")

P(64, "Dough V \u2192 ground X \u2192 GH (close range)", "F", "Easy to medium", None,
  ["Dough", "Godhuman", "Awakened"],
  "[F] Dough-V 700 \u2192 Dough-X(ground) 450 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 [F] Dough-C",
  "Easy to medium, and awakened Dough is required. The wiki suggests it against Buddha and other big-hitbox targets.")

P(65, "Dough air X \u2192 V hold \u2192 C \u2192 Saishi \u2192 SA", "F", "Easy", None,
  ["Dough", "Saishi", "Sanguine Art"],
  "[F] Dough-X(air) 450 \u2192 Dough-V(h500) 400 \u2192 Dough-C 400 \u2192 [S] Saishi-Z 400 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X",
  "Easy. The Saishi wait is my guess.")

P(66, "Dough + CDK + SA/GH", "F", "Easy", None,
  ["Dough", "Cyborg V3", "Cursed Dual Katana", "Godhuman", "Fruit stats"],
  "[F] Dough-V 700 \u2192 Cyborg-V3 150 \u2192 Dough-C 400 \u2192 [S] CDK-Z(h900) 120 \u2192 CDK-X 450 \u2192 [F] Dough-X(ground) 450 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t)",
  "Easy, fruit stats. Spam Dough X and CDK as fast as possible. The sequence shown uses "
  "Godhuman; the title also names SA as an alternative, so the preset stays findable when "
  "searching SA or Sanguine Art.")

P(67, "Dough + SA + CDK (fruit main one-shot)", "F", "Medium", None,
  ["Sanguine Art", "Dough", "Cursed Dual Katana", "Acidum Rifle", "Fruit main", "One-shot"],
  "[M] SA-C 450 \u2192 [F] Dough-X 450 \u2192 Dough-V(h500) 400 \u2192 Dough-C 400 \u2192 [S] CDK-Z(h900) 120 \u2192 CDK-X 450 \u2192 [G] Acidum-Z 300 \u2192 Acidum-X 300 \u2192 [M] SA-Z 800 \u2192 SA-X 450 \u2192 [F] Dough-Z",
  "Medium, described as one-shot and inescapable. The Acidum Rifle waits are my guesses.")

P(68, "Buddha \u2192 Electric Claw", "F", "Easy", None,
  ["Buddha", "Electric Claw", "M1", "Fruit main"],
  "[F] Buddha-V 700 \u2192 [M] EC-C 550 \u2192 jump \u2192 EC M1 spam",
  "Easy, fruit main. This is a brawler combo, and you should already be transformed with Z "
  "before you start. Jump is a manual step with no delay specified; EC M1 spam is a repeat step.")

P(69, "Buddha + M1 spam", "F", "Easy", None,
  ["Buddha", "Water Kung Fu", "M1"],
  "[F] Buddha-Z 600 \u2192 [M] WaterKungFu M1 spam",
  "Rated easy and recommended for beginners. This is the lowest-effort macro: hold the transform, then spam M1.")

P(70, "T-Rex + GH", "F", "Very easy", None,
  ["T-Rex", "Godhuman", "Fruit main"],
  "[F] T-Rex-X 400 \u2192 T-Rex-C 400 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t) 350 \u2192 [F] T-Rex-Z",
  "Very easy, fruit main. Be quick with the tail swipe if it doesn't kill after Sanguine Art X. You can swap SA in for GH.")

P(71, "T-Rex + Spikey Trident + GH", "F", "Easy", None,
  ["Godhuman", "Spikey Trident", "T-Rex", "One-shot", "Ghoul V3", "Shark V4"],
  "[M] GH-C(t) 400 \u2192 [S] ST-X 350 \u2192 [F] T-Rex-Z 300 \u2192 T-Rex-X(h to max) \u2192 T-Rex-C 400 \u2192 [M] GH-Z 850 \u2192 GH-X(t)",
  "Easy one-shot. Ghoul or Shark V4 is the suggested race. T-Rex-X(h to max) is a hold until "
  "fully charged; the source gives no millisecond duration or wait after it.")

P(72, "T-Rex + Gravity Blade + SA", "F", "Easy", None,
  ["Gravity Blade", "T-Rex", "Sanguine Art", "Cyborg V3", "One-shot"],
  "[S] GB-Z 250 \u2192 [F] T-Rex-C 400 \u2192 T-Rex-X(hold) \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 Cyborg-V3 150 \u2192 SA-X",
  "Easy, a simple one-shot. T-Rex-X(hold) has no hold duration and no wait specified in the source.")

P(73, "Control, base form", "F", "Easy to medium", None,
  ["Control", "Godhuman"],
  "[F] Control-X 400 \u2192 Control-C 400 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t)",
  "Easy to medium. Shift Lock is recommended and speed matters.")

P(74, "Control + Gravity Blade + Cyborg", "F", "Easy to medium", None,
  ["Control", "Gravity Blade", "Cyborg V3", "Godhuman"],
  "[S] GB-Z 250 \u2192 Cyborg-V3 150 \u2192 [F] Control-M1 \u00d73 (150 apart) \u2192 Control-C 400 \u2192 [M] GH-Z 850 \u2192 [F] Control-X 400 \u2192 [M] GH-X(t) 350 \u2192 GH-C(h)",
  "Easy to medium. Be fast with GH Z because Cyborg V3 only lasts 6.5 seconds, and the combo "
  "can be Instinct-tricked on Control M1. GH-C(h) has no hold duration specified; the timing "
  "table lists GH-C hold as h500 then 900 as a starting point.")

P(75, "Control + SA", "F", "Easy to medium", None,
  ["Sanguine Art", "Control"],
  "[M] SA-C 450 \u2192 SA-Z 800 \u2192 [F] Control-X 400 \u2192 Control-Z 400 \u2192 Control-C 400 \u2192 Control-V",
  "Easy to medium. Upgrade 2 is recommended.")

P(76, "Gas + Gravity Blade", "F", "Easy", None,
  ["Gravity Blade", "Gas", "Godhuman", "Fruit main"],
  "[S] GB-Z 250 \u2192 [F] Gas-C 400 \u2192 Gas-Z 300 \u2192 Gas-X 300 \u2192 [S] GB-X 400 \u2192 [M] GH-Z 850 \u2192 GH-X(t) 350 \u2192 GH-C(t) 400 \u2192 [F] Gas-F",
  "Easy and good for beginners, fruit main. Stay on the ground at close range.")

P(77, "Gas + CDK + SA", "F", "Easy", None,
  ["Gas", "Cursed Dual Katana", "Sanguine Art"],
  "[F] Gas-Z 300 \u2192 Gas-X 300 \u2192 [S] CDK-Z(h1000) 120 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X 450 \u2192 [F] Gas-C",
  "Described as easy but deadly.")

P(78, "Dragon beginner combo", "F", "Easy", None,
  ["Dragon Fruit", "Spikey Trident", "Godhuman"],
  "[F] Dragon-C 450 \u2192 [S] ST-X 350 \u2192 [F] Dragon-X 400 \u2192 [M] GH-X(t) 350 \u2192 GH-Z 850 \u2192 GH-C(t) 400 \u2192 [F] Dragon-Z",
  "Easy, and made for beginners. Dragon here is the Dragon fruit, not Dragon Trident or Dragon Talon.")

P(79, "Dragon straight", "F", "Easy to medium", None,
  ["Dragon Fruit", "Godhuman"],
  "[F] Dragon-Z 400 \u2192 Dragon-X 400 \u2192 Dragon-C 450 \u2192 [M] GH-Z 850 \u2192 GH-C(t) 400 \u2192 GH-X(t)",
  "Easy to medium. It may be hard to catch the enemy after Dragon C.")

P(80, "Shadow + Gravity Blade (very easy)", "F", "Very easy", None,
  ["Gravity Blade", "Shadow"],
  "[S] GB-Z 250 \u2192 [F] Shadow-V 500 \u2192 [S] GB-X",
  "Gravity Blade Z brings the enemy closer while breaking Instinct, so Shadow V can't be "
  "Instinct-tricked. It's short, with a high return.")

P(81, "Ghost", "F", "Easy to medium", None,
  ["Ghost", "Gravity Blade", "Sanguine Art", "Fruit main"],
  "[F] Ghost-V 500 \u2192 [S] GB-Z 250 \u2192 [F] Ghost-X 400 \u2192 Ghost-C 400 \u2192 [M] SA-C 450 \u2192 SA-Z 800 \u2192 SA-X",
  "Easy to medium, fruit main. Be quick with the follow-up after Ghost Z, because the opponent "
  "can get flung away. That warning comes from a related Ghost combo that uses Godhuman Z. "
  "This preset uses no Godhuman; the note is not indexed, so searching godhuman must not return #81.")

P(82, "Flame", "F", "Easy", None,
  ["Gravity Blade", "Flame", "Godhuman", "Skull Guitar", "Fruit stats", "One-shot"],
  "[S] GB-Z 250 \u2192 [F] Flame-C 450 \u2192 [M] GH-X(t) 350 \u2192 GH-Z 850 \u2192 GH-C(t) 400 \u2192 [G] SG-Z 300 \u2192 [F] Flame-V 600 \u2192 Flame-Z 400 \u2192 Flame-X",
  "Easy, fruit stats, one-shot.")

P(83, "Pain", "F", "Medium", None,
  ["Godhuman", "Pain", "Yama", "Fruit stats"],
  "[M] GH-C(t) 400 \u2192 [F] Pain-X 400 \u2192 [S] Yama-X 450 \u2192 [F] Pain-V 500 \u2192 Pain-C 400 \u2192 Pain-Z(t) 300 \u2192 [M] GH-Z 850 \u2192 GH-X(t)",
  "Medium, fruit stats. A strong Yama grip is recommended.")

# ------------------------------------------------------------------
# Category G - Sword + Sanguine Art (#84-#90)
# ------------------------------------------------------------------
P(84, "Dragon Trident (beginner SA combo)", "G", "Very easy", None,
  ["Dragon Trident", "Sanguine Art", "Sword stats"],
  "[S] DragonTrident-X 400 \u2192 DragonTrident-Z 400 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X",
  "Very easy, sword stats, good for PvP beginners. The Dragon Trident waits are my guesses.")

P(85, "Spikey Trident", "G", "Easy", None,
  ["Sanguine Art", "Spikey Trident"],
  "[M] SA-C 450 \u2192 [S] ST-X 350 \u2192 [M] SA-X 450 \u2192 SA-Z 800 \u2192 [S] ST-Z",
  "Easy.")

P(86, "Portal + Shark Anchor + SA", "G", "Easy", None,
  ["Portal", "Shark Anchor", "Sanguine Art"],
  "[F] Portal-X 400 \u2192 Portal-Z 1000 \u2192 [S] SAnc-Z(h500) 300 \u2192 SAnc-X 550 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X",
  "Easy, fairly easy with good damage.")

P(87, "Skull Guitar + Midnight Blade", "G", "Easy", None,
  ["Skull Guitar", "Midnight Blade", "Sanguine Art", "Flash Step"],
  "Flash Step \u2192 [G] SG-X 300 \u2192 [S] MB-Z 400 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X 450 \u2192 [S] MB-X 450 \u2192 [G] SG-Z",
  "Easy. Flash Step close first, then open with Skull Guitar X. It's strong unless the target "
  "Instinct-tricks. The Midnight Blade waits are my guesses. The leading Flash Step has no "
  "delay specified in the source; the first numbered wait is 300 ms after SG-X.")

P(88, "Ice + Gravity Blade + SA", "G", "Easy", None,
  ["Ice", "Gravity Blade", "Sanguine Art"],
  "[F] Ice-V 450 \u2192 Ice-C 350 \u2192 Ice-Z 400 \u2192 [S] GB-Z 250 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 SA-X",
  "Easy, with stats in fruit, melee and defense.")

P(89, "Gravity Blade + SA (can one-shot)", "G", "Easy to medium", None,
  ["Gravity Blade", "Sanguine Art", "One-shot"],
  "[S] GB-Z 250 \u2192 [M] SA-Z 800 \u2192 SA-C 450 \u2192 [S] GB-X 400 \u2192 [M] SA-X",
  "Easy to medium. The hard part is Bloodbane Drain, which sometimes aims upward and makes the next hit hard to land.")

P(90, "Dark Dagger + SA", "G", "Medium", None,
  ["Sanguine Art", "Dark Dagger", "Low ping"],
  "[M] SA-C 450 \u2192 [S] DD-X 300 \u2192 [M] SA-Z 800 \u2192 [S] DD-Z 300 \u2192 [M] SA-X",
  "Medium. It depends heavily on low ping, and Dark Dagger X needs careful aim.")
