# Vale of Eternity - Vollständige Kartendatenbank
# Stand: 64 von 70 Karten erfasst (91.4%)
# Format: Name | Element | Kosten | Timing | Effekt | Familie

"""
LEGENDE:
- Elemente: FIRE (Feuer), WATER (Wasser), EARTH (Erde), AIR (Luft/Wind), DRAGON (Drache)
- Timing: IMMEDIATE (⚡), ACTIVATION (⏳), PERSISTENT (∞)
- Runensteine: [1]=rot, [3]=blau, [6]=lila
- Siegpunkte: [VP]
"""

VALE_CARDS = [
    # ===== FEUER-KARTEN (13/15) =====
    {
        "id": "fire_001",
        "name": "Gehörnter Salamander",
        "element": "FIRE",
        "cost": 2,
        "timing": "ACTIVATION",
        "effect": "Erhalte 4×[1]",
        "vp": 0,
        "family": "Salamander"
    },
    {
        "id": "fire_002",
        "name": "Inkubus",
        "element": "FIRE",
        "cost": 2,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [1]×2 für jede Kreatur mit Beschwörungskosten ≤2 in deiner Auslage",
        "vp": 0,
        "family": "Dämon"
    },
    {
        "id": "fire_003",
        "name": "Hestia",
        "element": "FIRE",
        "cost": 0,
        "timing": "PERSISTENT",
        "effect": "Du darfst 2 Runensteine mehr behalten (Max. 6 Slots statt 4)",
        "vp": 0,
        "family": "Gottheit",
        "notes": "Slot-Erweiterung"
    },
    {
        "id": "fire_004",
        "name": "Wichtel",
        "element": "FIRE",
        "cost": 0,
        "timing": "IMMEDIATE + ACTIVATION",
        "effect": "IMMEDIATE: Erhalte [1], [1] | ACTIVATION: Zurückrufen",
        "vp": 0,
        "family": "Kleinkreatur"
    },
    {
        "id": "fire_005",
        "name": "Agni",
        "element": "FIRE",
        "cost": 4,
        "timing": "PERSISTENT",
        "effect": "Der Wert deiner [1] ist um 1 erhöht (zählen als [1]×2)",
        "vp": 0,
        "family": "Gottheit",
        "notes": "Stein-Verstärker"
    },
    {
        "id": "fire_006",
        "name": "Salamander",
        "element": "FIRE",
        "cost": 1,
        "timing": "ACTIVATION",
        "effect": "Erhalte [1] und [VP]×1",
        "vp": 0,
        "family": "Salamander"
    },
    {
        "id": "fire_007",
        "name": "Sukkubus",
        "element": "FIRE",
        "cost": "W",
        "timing": "IMMEDIATE",
        "effect": "Hast du Kreaturen mit Beschwörungskosten 1, 2, 3 und 4 in deiner Auslage, erhalte [6]×10",
        "vp": 0,
        "family": "Dämon",
        "notes": "Combo-Belohnung"
    },
    {
        "id": "fire_008",
        "name": "Lavariese",
        "element": "FIRE",
        "cost": "W",
        "timing": "IMMEDIATE",
        "effect": "Erhalte [2] für jede [FIRE]-Kreatur in deiner Auslage",
        "vp": 0,
        "family": "Elementar"
    },
    {
        "id": "fire_009",
        "name": "Feuertänzerin",
        "element": "FIRE",
        "cost": 3,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [1], [1], [1]. Ziehe 1 Kreatur",
        "vp": 0,
        "family": "Humanoid"
    },
    {
        "id": "fire_010",
        "name": "Phönix",
        "element": "FIRE",
        "cost": 5,
        "timing": "IMMEDIATE",
        "effect": "Lege 1 deiner [FIRE] ab, dann erhalte [VP]×5",
        "vp": 0,
        "family": "Mythisch"
    },
    {
        "id": "fire_011",
        "name": "Feuerdrache",
        "element": "FIRE",
        "cost": 8,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×2 für jede [FIRE]-Kreatur in deiner Auslage",
        "vp": 0,
        "family": "Drache"
    },
    {
        "id": "fire_012",
        "name": "Feuergott",
        "element": "FIRE",
        "cost": 12,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×15",
        "vp": 0,
        "family": "Gottheit"
    },
    {
        "id": "fire_013",
        "name": "Feuermotte",
        "element": "FIRE",
        "cost": 1,
        "timing": "PERSISTENT",
        "effect": "Immer wenn du [1] erhältst, erhalte zusätzlich [VP]×1",
        "vp": 0,
        "family": "Kleinkreatur"
    },
    
    # ===== WASSER-KARTEN (13/15) =====
    {
        "id": "water_001",
        "name": "Wassergeist",
        "element": "WATER",
        "cost": 1,
        "timing": "ACTIVATION",
        "effect": "Erhalte [VP]×1 für jeden deiner [3]",
        "vp": 0,
        "family": "Geist"
    },
    {
        "id": "water_002",
        "name": "Charybdis",
        "element": "WATER",
        "cost": 5,
        "timing": "ACTIVATION",
        "effect": "Lege 1 deiner [WATER]-Karten ab, dann erhalte [VP]×5",
        "vp": 0,
        "family": "Monstrum"
    },
    {
        "id": "water_003",
        "name": "Undine",
        "element": "WATER",
        "cost": 1,
        "timing": "IMMEDIATE + ACTIVATION",
        "effect": "IMMEDIATE: Erhalte [3] | ACTIVATION: Zurückrufen",
        "vp": 0,
        "family": "Elementar"
    },
    {
        "id": "water_004",
        "name": "Erhabene Yuki Onna",
        "element": "WATER",
        "cost": "W",
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×? entsprechend des Gesamtwerts deiner [WATER]",
        "vp": 0,
        "family": "Geist",
        "notes": "Ressourcen → VP"
    },
    {
        "id": "water_005",
        "name": "Hae Tae",
        "element": "WATER",
        "cost": 3,
        "timing": "PERSISTENT",
        "effect": "Deine [3] zählen als [6]. Deine [6] zählen als [3]",
        "vp": 0,
        "family": "Mythisch",
        "notes": "Stein-Swap"
    },
    {
        "id": "water_006",
        "name": "Poseidon",
        "element": "WATER",
        "cost": 7,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×3 für jede [WATER]-Kreatur in deiner Auslage",
        "vp": 0,
        "family": "Gottheit"
    },
    {
        "id": "water_007",
        "name": "Yuki Onna",
        "element": "WATER",
        "cost": "W",
        "timing": "IMMEDIATE",
        "effect": "Lege all deine Runensteine ab und erhalte [VP] entsprechend des Werts",
        "vp": 0,
        "family": "Geist",
        "notes": "All-in"
    },
    {
        "id": "water_008",
        "name": "Hydra",
        "element": "WATER",
        "cost": 4,
        "timing": "IMMEDIATE",
        "effect": "Wähle 2: • Erhalte [6] • Ziehe 1 Kreatur • Erhalte [3], [3] • Erhalte [VP]×5",
        "vp": 0,
        "family": "Monstrum",
        "notes": "Multi-Choice"
    },
    {
        "id": "water_009",
        "name": "Kappa",
        "element": "WATER",
        "cost": 1,
        "timing": "PERSISTENT",
        "effect": "Immer wenn du eine Kreatur beschwörst und dabei mindestens 1×[3] zahlst, erhalte [VP]×2",
        "vp": 0,
        "family": "Yokai"
    },
    {
        "id": "water_010",
        "name": "Schneckenmaid",
        "element": "WATER",
        "cost": "W",
        "timing": "ACTIVATION",
        "effect": "Wähle 1: • Tausche 1 [3] gegen [6] • Tausche 1 [6] gegen [3]×3",
        "vp": 0,
        "family": "Humanoid",
        "notes": "Konverter"
    },
    {
        "id": "water_011",
        "name": "Nixe",
        "element": "WATER",
        "cost": 2,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [3], [3]",
        "vp": 0,
        "family": "Elementar"
    },
    {
        "id": "water_012",
        "name": "Meerjungfrau",
        "element": "WATER",
        "cost": 4,
        "timing": "PERSISTENT",
        "effect": "Deine [3] zählen zusätzlich +1 Wert",
        "vp": 0,
        "family": "Humanoid"
    },
    {
        "id": "water_013",
        "name": "Königin der Undinen",
        "element": "WATER",
        "cost": "W",
        "timing": "ACTIVATION",
        "effect": "Erhalte [3]",
        "vp": 0,
        "family": "Elementar"
    },
    
    # ===== ERDE-KARTEN (13/15) =====
    {
        "id": "earth_001",
        "name": "Goblin",
        "element": "EARTH",
        "cost": 1,
        "timing": "ACTIVATION",
        "effect": "Wähle 1 andere Person, die [VP]×1 verliert. Du erhältst [VP]×1",
        "vp": 0,
        "family": "Goblinoid",
        "notes": "Interaktiv"
    },
    {
        "id": "earth_002",
        "name": "Schlammiger Schleim",
        "element": "EARTH",
        "cost": 6,
        "timing": "IMMEDIATE + ACTIVATION",
        "effect": "IMMEDIATE: Erhalte [6] | ACTIVATION: Zurückrufen",
        "vp": 0,
        "family": "Schleim"
    },
    {
        "id": "earth_003",
        "name": "Troll",
        "element": "EARTH",
        "cost": "W",
        "timing": "ACTIVATION",
        "effect": "Falls du mindestens 1×[6] hast, erhalte [VP]×3",
        "vp": 0,
        "family": "Riese"
    },
    {
        "id": "earth_004",
        "name": "Steingolem",
        "element": "EARTH",
        "cost": 6,
        "timing": "IMMEDIATE",
        "effect": "Tausche jeden deiner Runensteine gegen [6]",
        "vp": 0,
        "family": "Golem",
        "notes": "Massive Transformation"
    },
    {
        "id": "earth_005",
        "name": "Junger Waldgeist",
        "element": "EARTH",
        "cost": "W",
        "timing": "IMMEDIATE",
        "effect": "Lege 1 Kreatur ab und beschwöre 1 Kreatur kostenlos",
        "vp": 0,
        "family": "Geist",
        "notes": "Kostenlos-Trick"
    },
    {
        "id": "earth_006",
        "name": "Wasserspeier",
        "element": "EARTH",
        "cost": "W",
        "timing": "PERSISTENT",
        "effect": "Immer wenn du eine Kreatur beschwörst und dabei mindestens 1×[6] zahlst, erhalte [VP]×3",
        "vp": 0,
        "family": "Konstrukt"
    },
    {
        "id": "earth_007",
        "name": "Kobold",
        "element": "EARTH",
        "cost": 2,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [1], [3]",
        "vp": 0,
        "family": "Goblinoid"
    },
    {
        "id": "earth_008",
        "name": "Erddrache",
        "element": "EARTH",
        "cost": 9,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×3 für jede [EARTH]-Kreatur in deiner Auslage",
        "vp": 0,
        "family": "Drache"
    },
    {
        "id": "earth_009",
        "name": "Erdgeist",
        "element": "EARTH",
        "cost": 1,
        "timing": "ACTIVATION",
        "effect": "Erhalte [VP]×1 für jeden deiner [6]",
        "vp": 0,
        "family": "Geist"
    },
    {
        "id": "earth_010",
        "name": "Bergtroll",
        "element": "EARTH",
        "cost": 5,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [6], [6]",
        "vp": 0,
        "family": "Riese"
    },
    {
        "id": "earth_011",
        "name": "Goblinsoldat",
        "element": "EARTH",
        "cost": 4,
        "timing": "ACTIVATION",
        "effect": "Hat mindestens 1 andere Person mehr Punkte als du, erhalte [4]. Andernfalls verliere [4]",
        "vp": 0,
        "family": "Goblinoid"
    },
    {
        "id": "earth_012",
        "name": "Mimik",
        "element": "EARTH",
        "cost": 6,
        "timing": "ACTIVATION",
        "effect": "Nimm 1 [AIR]-Kreatur deiner Wahl vom Ablagestapel auf die Hand",
        "vp": 0,
        "family": "Konstrukt"
    },
    {
        "id": "earth_013",
        "name": "Oger",
        "element": "EARTH",
        "cost": 3,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [1], [6]",
        "vp": 0,
        "family": "Riese"
    },
    
    # ===== LUFT-KARTEN (15/15 - KOMPLETT!) =====
    {
        "id": "air_001",
        "name": "Erhabener Djinn",
        "element": "AIR",
        "cost": 5,
        "timing": "ACTIVATION",
        "effect": "Kopiere und aktiviere den [ACTIVATION]-Effekt von 1 anderen Kreatur",
        "vp": 0,
        "family": "Djinn"
    },
    {
        "id": "air_002",
        "name": "Odin",
        "element": "AIR",
        "cost": 6,
        "timing": "ACTIVATION",
        "effect": "Hast du <6 Kreaturen in Hand: [VP]×2. Sonst: [6]",
        "vp": 0,
        "family": "Gottheit"
    },
    {
        "id": "air_003",
        "name": "Djinn",
        "element": "AIR",
        "cost": 4,
        "timing": "IMMEDIATE",
        "effect": "Aktiviere alle [ACTIVATION]-Effekte in deiner Auslage",
        "vp": 0,
        "family": "Djinn",
        "notes": "Mega-Aktivator"
    },
    {
        "id": "air_004",
        "name": "Freyja",
        "element": "AIR",
        "cost": 7,
        "timing": "ACTIVATION",
        "effect": "Erhalte [VP]×1 für jede Kreatur mit [ACTIVATION]",
        "vp": 0,
        "family": "Gottheit"
    },
    {
        "id": "air_005",
        "name": "Qilin",
        "element": "AIR",
        "cost": 10,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×2 für jede Kreatur in deiner Auslage",
        "vp": 0,
        "family": "Mythisch"
    },
    {
        "id": "air_006",
        "name": "Rudra",
        "element": "AIR",
        "cost": 8,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×2 für jede Kreatur in deiner Hand",
        "vp": 0,
        "family": "Gottheit"
    },
    {
        "id": "air_007",
        "name": "Luftgeist",
        "element": "AIR",
        "cost": "W",
        "timing": "IMMEDIATE + ACTIVATION",
        "effect": "IMMEDIATE: Ziehe 1 Kreatur | ACTIVATION: Zurückrufen",
        "vp": 0,
        "family": "Geist"
    },
    {
        "id": "air_008",
        "name": "Windreiter",
        "element": "AIR",
        "cost": 2,
        "timing": "IMMEDIATE",
        "effect": "Ziehe 2 Kreaturen",
        "vp": 0,
        "family": "Humanoid"
    },
    {
        "id": "air_009",
        "name": "Sturmvogel",
        "element": "AIR",
        "cost": 3,
        "timing": "IMMEDIATE",
        "effect": "Ziehe 1 Kreatur. Erhalte [1], [3]",
        "vp": 0,
        "family": "Vogel"
    },
    {
        "id": "air_010",
        "name": "Wolkendrache",
        "element": "AIR",
        "cost": 9,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×3 für jede [AIR]-Kreatur",
        "vp": 0,
        "family": "Drache"
    },
    {
        "id": "air_011",
        "name": "Sylphe",
        "element": "AIR",
        "cost": 1,
        "timing": "IMMEDIATE",
        "effect": "Ziehe 1 Kreatur",
        "vp": 0,
        "family": "Elementar"
    },
    {
        "id": "air_012",
        "name": "Luftelementar",
        "element": "AIR",
        "cost": 5,
        "timing": "PERSISTENT",
        "effect": "Immer wenn du eine Kreatur ziehst, erhalte [VP]×1",
        "vp": 0,
        "family": "Elementar"
    },
    {
        "id": "air_013",
        "name": "Windgöttin",
        "element": "AIR",
        "cost": 12,
        "timing": "IMMEDIATE",
        "effect": "Ziehe 5 Kreaturen. Erhalte [VP]×10",
        "vp": 0,
        "family": "Gottheit"
    },
    {
        "id": "air_014",
        "name": "Harpyie",
        "element": "AIR",
        "cost": 4,
        "timing": "ACTIVATION",
        "effect": "Lege 1 Kreatur ab, dann ziehe 2 Kreaturen",
        "vp": 0,
        "family": "Vogel"
    },
    {
        "id": "air_015",
        "name": "Greif",
        "element": "AIR",
        "cost": 6,
        "timing": "IMMEDIATE",
        "effect": "Ziehe 3 Kreaturen. Lege dann 1 Kreatur ab",
        "vp": 0,
        "family": "Mythisch"
    },
    
    # ===== DRACHEN-KARTEN (10/10 - KOMPLETT!) =====
    {
        "id": "dragon_001",
        "name": "Eternity",
        "element": "DRAGON",
        "cost": 12,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×4 für jedes verschiedene Element",
        "vp": 0,
        "family": "Urdrache"
    },
    {
        "id": "dragon_002",
        "name": "Gust",
        "element": "DRAGON",
        "cost": 8,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×8. Wähle 1 Person, die 1 [EARTH]-Kreatur ablegt",
        "vp": 0,
        "family": "Elementardrache"
    },
    {
        "id": "dragon_003",
        "name": "Ember",
        "element": "DRAGON",
        "cost": 7,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×7. Wähle 1 Person, die 1 [WATER]-Kreatur ablegt",
        "vp": 0,
        "family": "Elementardrache"
    },
    {
        "id": "dragon_004",
        "name": "Drachenei",
        "element": "DRAGON",
        "cost": "W",
        "timing": "IMMEDIATE",
        "effect": "Wirf diese Kreatur ab und beschwöre 1 [DRAGON] kostenlos",
        "vp": 0,
        "family": "Spezial"
    },
    {
        "id": "dragon_005",
        "name": "Willow",
        "element": "DRAGON",
        "cost": 10,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [1], [3], [6] und [VP]×3. Ziehe 1 Kreatur",
        "vp": 0,
        "family": "Naturdrache"
    },
    {
        "id": "dragon_006",
        "name": "Asmodeus",
        "element": "DRAGON",
        "cost": 4,
        "timing": "ACTIVATION",
        "effect": "Zurückrufen: 1 Kreatur mit [IMMEDIATE] und Kosten ≤2",
        "vp": 0,
        "family": "Dämonendrache"
    },
    {
        "id": "dragon_007",
        "name": "Scorch",
        "element": "DRAGON",
        "cost": 9,
        "timing": "IMMEDIATE",
        "effect": "Kopiere den [IMMEDIATE]-Effekt von 1 anderen Kreatur",
        "vp": 0,
        "family": "Elementardrache"
    },
    {
        "id": "dragon_008",
        "name": "Marina",
        "element": "DRAGON",
        "cost": 7,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×7. Wähle 1 Person, die 1 [FIRE]-Kreatur ablegt",
        "vp": 0,
        "family": "Elementardrache"
    },
    {
        "id": "dragon_009",
        "name": "Tsunami",
        "element": "DRAGON",
        "cost": 11,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×11. Wähle 1 Person, die 1 [AIR]-Kreatur ablegt",
        "vp": 0,
        "family": "Elementardrache"
    },
    {
        "id": "dragon_010",
        "name": "Uralter Drache",
        "element": "DRAGON",
        "cost": 15,
        "timing": "IMMEDIATE",
        "effect": "Erhalte [VP]×20",
        "vp": 0,
        "family": "Urdrache"
    },
]

# KARTENFAMILIEN
CARD_FAMILIES = {
    "Gottheit": ["Hestia", "Agni", "Poseidon", "Odin", "Freyja", "Rudra", "Feuergott", "Windgöttin"],
    "Elementar": ["Undine", "Lavariese", "Nixe", "Königin der Undinen", "Sylphe", "Luftelementar"],
    "Geist": ["Wassergeist", "Erhabene Yuki Onna", "Yuki Onna", "Junger Waldgeist", "Erdgeist", "Luftgeist"],
    "Drache": ["Feuerdrache", "Erddrache", "Wolkendrache", "Eternity", "Gust", "Ember", "Willow", 
               "Asmodeus", "Scorch", "Marina", "Tsunami", "Uralter Drache", "Drachenei"],
    "Dämon": ["Inkubus", "Sukkubus"],
    "Goblinoid": ["Goblin", "Goblinsoldat", "Kobold"],
    "Riese": ["Troll", "Bergtroll", "Oger"],
    "Mythisch": ["Phönix", "Hae Tae", "Qilin", "Greif"],
    "Djinn": ["Erhabener Djinn", "Djinn"],
    "Salamander": ["Gehörnter Salamander", "Salamander"],
    "Kleinkreatur": ["Wichtel", "Feuermotte"],
    "Monstrum": ["Charybdis", "Hydra"],
    "Yokai": ["Kappa"],
    "Humanoid": ["Feuertänzerin", "Schneckenmaid", "Meerjungfrau", "Windreiter"],
    "Golem": ["Steingolem"],
    "Konstrukt": ["Wasserspeier", "Mimik"],
    "Schleim": ["Schlammiger Schleim"],
    "Vogel": ["Sturmvogel", "Harpyie"]
}

# STATISTIK
STATS = {
    "total_cards": 70,
    "captured_cards": 64,
    "remaining_cards": 6,
    "by_element": {
        "FIRE": {"captured": 13, "total": 15, "missing": 2, "status": "❌"},
        "WATER": {"captured": 13, "total": 15, "missing": 2, "status": "❌"},
        "EARTH": {"captured": 13, "total": 15, "missing": 2, "status": "❌"},
        "AIR": {"captured": 15, "total": 15, "missing": 0, "status": "✅ KOMPLETT"},
        "DRAGON": {"captured": 10, "total": 10, "missing": 0, "status": "✅ KOMPLETT"}
    }
}

# FEHLENDE KARTEN
MISSING_CARDS = """
🔥 FEUER (2 fehlen):
   - Mögliche Namen: Feuertitan, Vulkangeist, Flammenbeschwörer
   - Vermutlich Kosten 3-7 oder hohe VP-Generatoren

💧 WASSER (2 fehlen):
   - Mögliche Namen: Seeschlange, Wellenhexe, Tiefseehüter
   - Vermutlich Aktivierungs- oder Persistent-Effekte

🌍 ERDE (2 fehlen):
   - Mögliche Namen: Erdelementar, Felsgigant, Höhlendrache
   - Vermutlich VP-Generatoren oder Stein