"""
Vale of Eternity - Kartendatenbank V2
Action-basiertes System fuer automatische Effekt-Ausfuerung

Stand: 2025-10-24
Status: 54 einfache Karten mit Actions, 16 komplexe mit Decision-System
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

# ===== ENUMS =====
class Element(Enum):
    FIRE = "fire"
    WATER = "water"
    EARTH = "earth"
    AIR = "air"
    DRAGON = "dragon"

class EffectTiming(Enum):
    IMMEDIATE = "immediate"
    PERSISTENT = "persistent"
    ACTIVATION = "activation"

# ===== CARD DATA STRUKTUR =====
@dataclass
class CardData:
    """
    Kartendaten mit action-basiertem Effekt-System
    
    effect_actions: Liste von Aktionen die automatisch ausgefuert werden
    effect_function: FÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼r komplexe Karten mit Decision-System (spaeter)
    """
    id: str
    name: str
    element: Element
    cost: int
    timings: List[EffectTiming]
    
    # Neue Action-basierte Effekte
    effect_actions: List[Dict[str, Any]] = field(default_factory=list)
    
    # FÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼r komplexe Karten (spaeter)
    effect_function: Optional[str] = None  # Name der Funktion in vale_card_effects.py
    can_execute_function: Optional[str] = None
    
    # Metadaten
    notes: str = ""
    
    def has_simple_effect(self) -> bool:
        """Ist der Effekt automatisch ausfuerbar?"""
        return len(self.effect_actions) > 0 and self.effect_function is None
    
    def has_complex_effect(self) -> bool:
        """Braucht der Effekt Decision-System?"""
        return self.effect_function is not None
    
    def has_timing(self, timing: EffectTiming) -> bool:
        """PrÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼ft ob Karte ein bestimmtes Timing hat"""
        return timing in self.timings
    
    def can_execute_effect(self, game, player, timing: EffectTiming) -> bool:
        """Prueft ob Effekt mit diesem Timing ausfuerbar ist"""
        if not self.has_timing(timing):
            return True  # Kein Effekt = immer OK
        
        # Wenn can_execute_function definiert ist, rufe sie auf
        if self.can_execute_function:
            try:
                from vale_card_effects_final import CARD_EFFECTS
                can_execute_func = CARD_EFFECTS.get(self.can_execute_function)
                if can_execute_func:
                    return can_execute_func(game, player, timing)
            except Exception as e:
                print(f" Fehler beim Pruefen von '{self.can_execute_function}': {e}")
                return False
        
        # Wenn keine can_execute_function definiert, dann immer True
        return True

    
    def __repr__(self):
        return f"{self.name} ({self.element.value}, ${self.cost})"


# ===== ACTION TYPES DOKUMENTATION =====
"""
Verfuere Action Types:

1. add_stones
   {"type": "add_stones", "stones": [1, 3, 6]}

2. add_vp
   {"type": "add_vp", "amount": 5}

3. add_vp_per_creature
   {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"cost_lte": 2}}
   Filter: cost_lte, element, location (hand/tableau)

4. add_vp_per_element
   {"type": "add_vp_per_element", "vp_per": 3}

5. add_vp_per_stone
   {"type": "add_vp_per_stone", "vp_per": 1, "base_type": 3, "use_value": False}

6. draw
   {"type": "draw", "count": 1}

7. recall_self
   {"type": "recall_self"}

8. remove_stones
   {"type": "remove_stones", "base_type": 3, "count": 1}

9. transform_stones
   {"type": "transform_stones", "base_type": 1, "new_value": 2}

10. swap_all_stones
    {"type": "swap_all_stones", "to_base_type": 6}

11. clear_all_stones_for_vp
    {"type": "clear_all_stones_for_vp"}  # Yuki Onna
"""

# ===== FEUER-KARTEN (15) =====
FIRE_CARDS = [
    CardData("fire_001", "Gehoernter Salamander", Element.FIRE, 2, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_stones", "stones": [1, 1, 1, 1]}
        ],
        notes="AKTIVIERUNG: Erhalte 4x [1]"),
    
    CardData("fire_002", "Inkubus", Element.FIRE, 2, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"cost_lte": 2}}
        ],
        notes="SOFORTEFFEKT: Erhalte 2 VP fuer jede Kreatur mit Kosten <=2"),
    
    CardData("fire_003", "Hestia", Element.FIRE, 0, [EffectTiming.PERSISTENT],
        effect_actions=[
            {"type": "expand_stone_slots", "additional": 2}
        ],
        notes="DAUEREFFEKT: +2 Stein-Slots"),
    
    CardData("fire_004", "Wichtel", Element.FIRE, 0, [EffectTiming.IMMEDIATE, EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_stones", "stones": [1, 1]}  # IMMEDIATE Teil
        ],
        effect_function="effect_wichtel",
        notes="SOFORTEFFEKT: Erhalte 2x [1] | AKTIVIERUNG: Zurueckrufen"),
    
    CardData("fire_005", "Agni", Element.FIRE, 4, [EffectTiming.PERSISTENT],
        effect_actions=[
            {"type": "add_stone_modifier", "base_type": 1, "modifier": 1}
        ],
        notes="DAUEREFFEKT: [1] Steine haben Wert 2"),
    
    CardData("fire_006", "Salamander", Element.FIRE, 1, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_stones", "stones": [1]},
            {"type": "add_vp", "amount": 1}
        ],
        notes="AKTIVIERUNG: Erhalte [1] und 1 VP"),
    
    CardData("fire_007", "Sukkubus", Element.FIRE, 0, [EffectTiming.IMMEDIATE],
        effect_function="effect_sukkubus",  # KOMPLEX: Braucht PrÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼fung auf 1,2,3,4
        notes="SOFORTEFFEKT: Hast du Kreaturen mit Kosten 1 UND 2 UND 3 UND 4 in der Auslage -> Erhalte 10 VP"),
    
    CardData("fire_008", "Lavariese", Element.FIRE, 3, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"element": "FIRE"}}
        ],
        notes="SOFORTEFFEKT: Erhalte 2 VP fuer jede [FEUER]-Kreatur in deiner Auslage"),
    
    CardData("fire_009", "Phoenix", Element.FIRE, 3, [EffectTiming.PERSISTENT],
        effect_function="effect_phoenix",  # KOMPLEX: Event-basiert
        notes="DAUEREFFEKT: Immer wenn du eine Kreatur beschwoerst, erhalte 1 VP fuer jeden gezahlten [1]"),
    
    CardData("fire_010", "Asmodeus", Element.FIRE, 4, [EffectTiming.ACTIVATION],
        effect_function="effect_asmodeus",
        can_execute_function="can_execute_asmodeus",
        notes="AKTIVIERUNG: Zurueckrufen: 1 Kreatur mit SOFORTEFFEKT und Kosten <=2"),
    
    CardData("fire_011", "Flammenfuchs", Element.FIRE, 1, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 1, "filter": {"location": "hand"}}
        ],
        notes="SOFORTEFFEKT: Erhalte [1] fuer jede Kreatur auf deiner Hand"),
    
    CardData("fire_012", "Balog", Element.FIRE, 4, [EffectTiming.ACTIVATION],
        effect_function="effect_balog",
        notes="AKTIVIERUNG: Zurueckrufen: 1 [FEUER]-Kreatur mit SOFORTEFFEKT"),
    
    CardData("fire_013", "Surtur", Element.FIRE, 4, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_element", "vp_per": 2}
        ],
        notes="SOFORTEFFEKT: Erhalte 2 VP fuer jedes verschiedene Element in deiner Auslage"),
    
    CardData("fire_014", "Brennender Schaedel", Element.FIRE, 3, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "remove_stones", "base_type": 1, "count": 1},
            {"type": "add_vp", "amount": 3}
        ],
        can_execute_function="can_execute_brennender_schaedel",
        notes="AKTIVIERUNG: Lege 1x [1] ab -> Erhalte 3 VP"),
    
    CardData("fire_015", "Ifrit", Element.FIRE, 2, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 1, "filter": {"location": "tableau"}}
        ],
        notes="SOFORTEFFEKT: Erhalte 1 VP fuer jede Kreatur in deiner Auslage"),
]

# ===== WASSER-KARTEN (15) =====
WATER_CARDS = [
    CardData("water_001", "Wassergeist", Element.WATER, 1, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_vp_per_stone", "vp_per": 1, "base_type": 3, "use_value": False}
        ],
        can_execute_function="can_execute_wassergeist",
        notes="AKTIVIERUNG: Erhalte 1 VP fuer jeden [3]-Stein"),
    
    CardData("water_002", "Charybdis", Element.WATER, 5, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "remove_stones", "base_type": 3, "count": 1},
            {"type": "add_vp", "amount": 5}
        ],
        can_execute_function="can_execute_charybdis",
        notes="AKTIVIERUNG: Lege 1x [3] ab -> Erhalte 5 VP"),
    
    CardData("water_003", "Undine", Element.WATER, 1, [EffectTiming.IMMEDIATE, EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_stones", "stones": [3]}  # IMMEDIATE Teil
        ],
        effect_function="effect_undine",
        notes="SOFORTEFFEKT: Erhalte [3] | AKTIVIERUNG: Zurueckrufen"),
    
    CardData("water_004", "Erhabene Yuki Onna", Element.WATER, 3, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_stone", "vp_per": 1, "base_type": 3, "use_value": True}
        ],
        notes="SOFORTEFFEKT: Erhalte VP = Gesamtwert aller [3]-Steine"),
    
    CardData("water_005", "Hae Tae", Element.WATER, 3, [EffectTiming.PERSISTENT],
        effect_function="effect_hae_tae",  # KOMPLEX: Swap-Modifier
        notes="DAUEREFFEKT: [3] zaehlen als [6], [6] zaehlen als [3]"),
    
    CardData("water_006", "Poseidon", Element.WATER, 7, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 3, "filter": {"element": "WATER"}}
        ],
        notes="SOFORTEFFEKT: Erhalte 3 VP fuer jede [WASSER]-Kreatur in deiner Auslage"),
    
    CardData("water_007", "Yuki Onna", Element.WATER, 0, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "clear_all_stones_for_vp"}
        ],
        notes="SOFORTEFFEKT: Lege ALLE Steine ab und erhalte VP = deren Gesamtwert"),
    
    CardData("water_008", "Hydra", Element.WATER, 4, [EffectTiming.IMMEDIATE],
        effect_function="effect_hydra",
        notes="SOFORTEFFEKT: Waehle 2 von 4 Optionen: [6] / Ziehe 1 / 2x[3] / 4 VP"),
    
    CardData("water_009", "Kappa", Element.WATER, 1, [EffectTiming.PERSISTENT],
        effect_function="effect_kappa",  # KOMPLEX: Event-basiert
        notes="DAUEREFFEKT: Immer wenn du mit [3] beschwoerst, erhalte 2 VP"),
    
    CardData("water_010", "Schneckenmaid", Element.WATER, 3, [EffectTiming.ACTIVATION],
        effect_function="effect_schneckenmaid",
        can_execute_function="can_execute_schneckenmaid",
        notes="AKTIVIERUNG: Tausche 1x [3] -> 1x [6] ODER 1x [6] -> 3x [3]"),
    
    CardData("water_011", "Koenigin der Undinen", Element.WATER, 3, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_stones", "stones": [3]}
        ],
        notes="AKTIVIERUNG: Erhalte [3]"),
    
    CardData("water_012", "Triton", Element.WATER, 4, [EffectTiming.PERSISTENT],
        effect_function="effect_triton",  # KOMPLEX: Event-basiert (Draft-Phase)
        notes="DAUEREFFEKT: Immer wenn du eine [WASSER]-Kreatur zaehmst, erhalte 2x [3]"),
    
    CardData("water_013", "Leviathan", Element.WATER, 4, [EffectTiming.IMMEDIATE],
        effect_function="effect_leviathan",
        can_execute_function="can_execute_leviathan",
        notes="SOFORTEFFEKT: Erhalte 7 VP. Waehle 1 Person, die 1 [DRACHE]-Kreatur ablegt"),
    
    CardData("water_014", "Wasserriese", Element.WATER, 4, [EffectTiming.IMMEDIATE, EffectTiming.PERSISTENT],
        effect_actions=[
            {"type": "add_stones", "stones": [3, 3]},  # IMMEDIATE
            {"type": "add_stone_modifier", "base_type": 3, "modifier": 1},  # PERSISTENT
            {"type": "add_stone_modifier", "base_type": 6, "modifier": 1}   # PERSISTENT
        ],
        notes="SOFORTEFFEKT: Erhalte 2x [3] | DAUEREFFEKT: Der Wert der [3] und [6] -Steine sind um 1 erhoeht"),
    
    CardData("water_015", "Nessie", Element.WATER, 2, [EffectTiming.ACTIVATION],
        effect_function="effect_nessie",  # Braucht PrÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼fung auf DRAGON
        notes="AKTIVIERUNG: Hast du KEINE [DRACHE]-Kreatur -> Erhalte 2 VP"),
]

# ===== ERDE-KARTEN (15) =====
EARTH_CARDS = [
    CardData("earth_001", "Goblin", Element.EARTH, 1, [EffectTiming.ACTIVATION],
        effect_function="effect_goblin",
        notes="AKTIVIERUNG: Waehle 1 Person die 1 VP verliert. Du erhaeltst 1 VP"),
    
    CardData("earth_002", "Schlammiger Schleim", Element.EARTH, 6, [EffectTiming.IMMEDIATE, EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_vp", "amount": 6}  # IMMEDIATE
        ],
        effect_function="effect_schlammiger_schleim",
        notes="SOFORTEFFEKT: Erhalte 6 VP | AKTIVIERUNG: Zurueckrufen"),
    
    CardData("earth_003", "Troll", Element.EARTH, 3, [EffectTiming.ACTIVATION],
        effect_function="effect_troll",  # Braucht PrÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼fung auf [6]
        notes="AKTIVIERUNG: Falls du mindestens 1x [6] hast -> Erhalte 3 VP"),
    
    CardData("earth_004", "Steingolem", Element.EARTH, 6, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "swap_all_stones", "to_base_type": 6}
        ],
        notes="SOFORTEFFEKT: Tausche ALLE Steine gegen [6]"),
    
    CardData("earth_005", "Junger Waldgeist", Element.EARTH, 0, [EffectTiming.IMMEDIATE],
        effect_function="effect_junger_waldgeist",
        can_execute_function="can_execute_junger_waldgeist",
        notes="SOFORTEFFEKT: Lege 1 Kreatur von deiner Hand ab, dann beschwoere 1 andere kostenlos"),
    
    CardData("earth_006", "Wasserspeier", Element.EARTH, 2, [EffectTiming.PERSISTENT],
        effect_function="effect_wasserspeier",  # KOMPLEX: Event-basiert
        notes="DAUEREFFEKT: Immer wenn du mit [6] beschwoerst, erhalte 3 VP"),
    
    CardData("earth_007", "Goblinsoldat", Element.EARTH, 4, [EffectTiming.ACTIVATION],
        effect_function="effect_goblinsoldat",  # Braucht Vergleich mit Gegnern
        notes="AKTIVIERUNG: Hat 1 andere Person mehr VP als du -> +4 VP. Sonst -> -4 VP"),
    
    CardData("earth_008", "Mimik", Element.EARTH, 6, [EffectTiming.ACTIVATION],
        effect_function="effect_mimik",
        can_execute_function="can_execute_mimik",
        notes="AKTIVIERUNG: Nimm 1 [ERDE]-Kreatur vom Ablagestapel auf die Hand"),
    
    CardData("earth_009", "Zerberus", Element.EARTH, 5, [EffectTiming.IMMEDIATE],
        effect_function="effect_zerberus",
        notes="SOFORTEFFEKT: Lege bis zu 3 Kreaturen aus deiner Auslage ab"),
    
    CardData("earth_010", "Behemoth", Element.EARTH, 9, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_element", "vp_per": 3}
        ],
        notes="SOFORTEFFEKT: Erhalte 3 VP fuer jedes verschiedene Element in deiner Auslage"),
    
    CardData("earth_011", "Basilisk", Element.EARTH, 3, [EffectTiming.ACTIVATION],
        effect_function="effect_basilisk",
        notes="AKTIVIERUNG: Waehle VP-Stein Tausch: Verliere 0/1/2 VP -> Erhalte [1]/[3]/[6]"),
    
    CardData("earth_012", "Sandriese", Element.EARTH, 10, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 4, "filter": {"element": "EARTH"}}
        ],
        notes="SOFORTEFFEKT: Erhalte 4 VP fuer jede [ERDE]-Kreatur in deiner Auslage"),
    
    CardData("earth_013", "Medusa", Element.EARTH, 4, [EffectTiming.ACTIVATION],
        effect_function="effect_medusa",
        can_execute_function="can_execute_medusa",
        notes="AKTIVIERUNG: Lege 1 Kreatur von deiner Hand ab -> Erhalte [6]"),
    
    CardData("earth_014", "Felsengolem", Element.EARTH, 6, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_stone", "vp_per": 1, "base_type": 6, "use_value": True}
        ],
        notes="SOFORTEFFEKT: Erhalte VP = Gesamtwert aller [6]-Steine"),
    
    CardData("earth_015", "Waldgeist", Element.EARTH, 2, [EffectTiming.IMMEDIATE],
        effect_function="effect_waldgeist",
        can_execute_function="can_execute_waldgeist",
        notes="SOFORTEFFEKT: Lege 1 Kreatur von deiner Hand ab -> Erhalte VP = deren Kosten"),
]

# ===== LUFT-KARTEN (15) =====
AIR_CARDS = [
    CardData("air_001", "Erhabener Djinn", Element.AIR, 5, [EffectTiming.ACTIVATION],
        effect_function="effect_erhabener_djinn",
        can_execute_function="can_execute_erhabener_djinn",
        notes="AKTIVIERUNG: Kopiere AKTIVIERUNG von 1 anderen Kreatur und fuehre sie aus"),
    
    CardData("air_002", "Odin", Element.AIR, 6, [EffectTiming.ACTIVATION],
        effect_function="effect_odin",  # Braucht PrÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼fung HandgrÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¶ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â¦Ãƒâ€šÃ‚Â¸e
        notes="AKTIVIERUNG: Weniger als 6 Karten auf Hand -> Erhalte 2 VP. Sonst -> Erhalte [6]"),
    
    CardData("air_003", "Djinn", Element.AIR, 4, [EffectTiming.IMMEDIATE],
        effect_function="effect_djinn",
        notes="SOFORTEFFEKT: Aktiviere ALLE AKTIVIERUNG-Effekte in deiner Auslage"),
    
    CardData("air_004", "Freyja", Element.AIR, 7, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 1, "filter": {"has_timing": "ACTIVATION"}}
        ],
        notes="AKTIVIERUNG: Erhalte 1 VP fuer jede Kreatur mit AKTIVIERUNG in deiner Auslage"),
    
    CardData("air_005", "Qilin", Element.AIR, 10, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"location": "tableau"}}
        ],
        notes="SOFORTEFFEKT: Erhalte 2 VP fuer jede Kreatur in deiner Auslage"),
    
    CardData("air_006", "Rudra", Element.AIR, 8, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"location": "hand"}}
        ],
        notes="SOFORTEFFEKT: Erhalte 2 VP fuer jede Kreatur auf deiner Hand"),
    
    CardData("air_007", "Luftgeist", Element.AIR, 3, [EffectTiming.IMMEDIATE, EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "draw", "count": 1}  # IMMEDIATE
        ],
        effect_function="effect_luftgeist",
        notes="SOFORTEFFEKT: Ziehe 1 Kreatur | AKTIVIERUNG: Zurueckrufen"),
    
    CardData("air_008", "Sylphe", Element.AIR, 4, [EffectTiming.IMMEDIATE, EffectTiming.PERSISTENT],
        effect_actions=[
            {"type": "draw", "count": 1}  # IMMEDIATE
        ],
        notes="SOFORTEFFEKT: Ziehe 1 Kreatur | DAUEREFFEKT: Immer wenn du eine Kreatur beschwoerst, erhalte 1 VP"),
    
    CardData("air_009", "Harpyie", Element.AIR, 3, [EffectTiming.ACTIVATION],
        effect_function="effect_harpyie",  # Braucht Vergleich Hand==Tableau
        notes="AKTIVIERUNG: Hast du so viele Karten auf der Hand wie in der Auslage, erhalte 3 VP"),
    
    CardData("air_010", "Greif", Element.AIR, 7, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "draw", "count": 1}
        ],
        notes="AKTIVIERUNG: Ziehe 1 Kreatur"),
    
    CardData("air_011", "Pegasus", Element.AIR, 3, [EffectTiming.IMMEDIATE, EffectTiming.PERSISTENT],
        effect_actions=[
            {"type": "draw", "count": 1},  # IMMEDIATE
            {"type": "add_cost_modifier", "amount": -1}  # PERSISTENT
        ],
        notes="SOFORTEFFEKT: Ziehe 1 Kreatur | DAUEREFFEKT: Deine Beschwoerungskosten sind um 1 reduziert"),
    
    CardData("air_012", "Boreas", Element.AIR, 4, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 1, "filter": {"element": "AIR"}},
            {"type": "recall_self"}
        ],
        notes="SOFORTEFFEKT: Erhalte 1 VP fuer jede [LUFT]-Kreatur in deiner Auslage. Dann zurueckrufen"),
    
    CardData("air_013", "Hippogreif", Element.AIR, 4, [EffectTiming.IMMEDIATE, EffectTiming.PERSISTENT],
        effect_actions=[
            {"type": "draw", "count": 1},  # IMMEDIATE
            {"type": "add_cost_modifier", "amount": -2, "filter": {"element": "AIR"}}  # PERSISTENT
        ],
        notes="SOFORTEFFEKT: Ziehe 1 Kreatur | DAUEREFFEKT: Deine [LUFT] Beschwoerungskosten sind um 2 reduziert"),
    
    CardData("air_014", "Walkuere", Element.AIR, 5, [EffectTiming.ACTIVATION],
        effect_actions=[
            {"type": "add_vp_per_element", "vp_per": 1}
        ],
        notes="AKTIVIERUNG: Erhalte 1 VP fuer jedes verschiedene Element in deiner Auslage"),
    
    CardData("air_015", "Tengu", Element.AIR, 3, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp", "amount": 6},
            {"type": "move_to_deck"}
        ],
        notes="SOFORTEFFEKT: Erhalte 6 VP. Die Karte kommt dann oben auf den Nachziehstapel"),
]

# ===== DRACHEN-KARTEN (10) =====
DRAGON_CARDS = [
    CardData("dragon_001", "Eternity", Element.DRAGON, 12, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_element", "vp_per": 4}
        ],
        notes="SOFORTEFFEKT: Erhalte 4 VP fuer jedes verschiedene Element in deiner Auslage"),
    
    CardData("dragon_002", "Gust", Element.DRAGON, 8, [EffectTiming.IMMEDIATE],
        effect_function="effect_gust",
        can_execute_function="can_execute_gust",
        notes="SOFORTEFFEKT: Erhalte 8 VP. Waehle 1 Person, die 1 [ERDE]-Kreatur ablegt"),
    
    CardData("dragon_003", "Ember", Element.DRAGON, 7, [EffectTiming.IMMEDIATE],
        effect_function="effect_ember",
        can_execute_function="can_execute_ember",
        notes="SOFORTEFFEKT: Erhalte 7 VP. Waehle 1 Person, die 1 [WASSER]-Kreatur ablegt"),
    
    CardData("dragon_004", "Drachenei", Element.DRAGON, 3, [EffectTiming.IMMEDIATE],
        effect_function="effect_drachenei",
        can_execute_function="can_execute_drachenei",
        notes="SOFORTEFFEKT: Lege diese Karte ab, dann beschwoere 1 [DRACHE] von deiner Hand kostenlos"),
    
    CardData("dragon_005", "Willow", Element.DRAGON, 10, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_stones", "stones": [1, 3, 6]},
            {"type": "add_vp", "amount": 3},
            {"type": "draw", "count": 1}
        ],
        notes="SOFORTEFFEKT: Erhalte [1], [3], [6], 3 VP und ziehe 1 Kreatur"),
    
    CardData("dragon_006", "Scorch", Element.DRAGON, 9, [EffectTiming.IMMEDIATE],
        effect_function="effect_scorch",
        notes="SOFORTEFFEKT: Kopiere SOFORTEFFEKT von 1 anderen Kreatur und fuehre ihn aus"),
    
    CardData("dragon_007", "Marina", Element.DRAGON, 7, [EffectTiming.IMMEDIATE],
        effect_function="effect_marina",
        can_execute_function="can_execute_marina",
        notes="SOFORTEFFEKT: Erhalte 7 VP. Waehle 1 Person, die 1 [FEUER]-Kreatur ablegt"),
    
    CardData("dragon_008", "Tidal", Element.DRAGON, 5, [EffectTiming.IMMEDIATE],
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 5, "filter": {"element": "DRAGON"}}
        ],
        notes="SOFORTEFFEKT: Erhalte 5 VP fuer jede [DRACHE]-Kreatur in deiner Auslage"),
    
    CardData("dragon_009", "Boulder", Element.DRAGON, 8, [EffectTiming.IMMEDIATE],
        effect_function="effect_boulder",
        can_execute_function="can_execute_boulder",
        notes="SOFORTEFFEKT: Erhalte 8 VP. Waehle 1 Person, die 1 [LUFT]-Kreatur ablegt"),
    
    CardData("dragon_010", "Aeris", Element.DRAGON, 9, [EffectTiming.IMMEDIATE],
        effect_function="effect_aeris",
        can_execute_function="can_execute_aeris",
        notes="SOFORTEFFEKT: Zurueckrufen: 1 andere Kreatur. Erhalte VP in hoehe der aufgedruckten Beschwoerungskosten"),
]

# ===== ZUSAMMENFASSUNG =====
ALL_CARDS = FIRE_CARDS + WATER_CARDS + EARTH_CARDS + AIR_CARDS + DRAGON_CARDS

# Index fuer schnellen Zugriff
CARDS_BY_ID = {card.id: card for card in ALL_CARDS}
CARDS_BY_NAME = {card.name: card for card in ALL_CARDS}

# Statistiken
SIMPLE_CARDS = [c for c in ALL_CARDS if c.has_simple_effect()]
COMPLEX_CARDS = [c for c in ALL_CARDS if c.has_complex_effect()]

STATS = {
    "total": len(ALL_CARDS),
    "simple": len(SIMPLE_CARDS),
    "complex": len(COMPLEX_CARDS),
    "by_element": {
        "FIRE": len(FIRE_CARDS),
        "WATER": len(WATER_CARDS),
        "EARTH": len(EARTH_CARDS),
        "AIR": len(AIR_CARDS),
        "DRAGON": len(DRAGON_CARDS)
    }
}

if __name__ == "__main__":
    print("=== VALE OF ETERNITY - KARTENDATENBANK V2 ===\n")
    print(f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã¢â‚¬Â¦ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â¦ Gesamt: {STATS['total']}/70 Karten\n")
    
    print(f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â°ÃƒÆ’Ã¢â‚¬Â¦Ãƒâ€šÃ‚Â¸ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€¦Ã¢â‚¬Å“ÃƒÆ’Ã¢â‚¬Â¦Ãƒâ€šÃ‚Â  Einfache Karten (Auto):    {STATS['simple']}")
    print(f"ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â°ÃƒÆ’Ã¢â‚¬Â¦Ãƒâ€šÃ‚Â¸ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â§ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â© Komplexe Karten (Decision): {STATS['complex']}\n")
    
    print("Nach Element:")
    for element, count in STATS['by_element'].items():
        expected = 10 if element == "DRAGON" else 15
        status = "ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã¢â‚¬Â¦ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â¦" if count == expected else "ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚ÂÃƒÆ’Ã¢â‚¬Â¦ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢"
        print(f"  {status} {element}: {count}/{expected}")
    
    print("\n=== BEISPIELE EINFACHER KARTEN ===")
    for card in SIMPLE_CARDS[:3]:
        print(f"\n{card.name} ({card.id}):")
        print(f"  Timing: {card.timing.value}")
        print(f"  Actions: {card.effect_actions}")
    
    print("\n=== BEISPIELE KOMPLEXER KARTEN ===")
    for card in COMPLEX_CARDS[:3]:
        print(f"\n{card.name} ({card.id}):")
        print(f"  Function: {card.effect_function}")
        print(f"  Notes: {card.notes}")