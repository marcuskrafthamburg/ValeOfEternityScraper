"""
Vale of Eternity - Kartendatenbank V2
Action-basiertes System für automatische Effekt-Ausführung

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
    IMMEDIATE_ACTIVATION = "immediate_activation"
    IMMEDIATE_PERSISTENT = "immediate_persistent"

# ===== CARD DATA STRUKTUR =====
@dataclass
class CardData:
    """
    Kartendaten mit action-basiertem Effekt-System
    
    effect_actions: Liste von Aktionen die automatisch ausgeführt werden
    effect_function: Für komplexe Karten mit Decision-System (später)
    """
    id: str
    name: str
    element: Element
    cost: int
    timing: EffectTiming
    
    # Neue Action-basierte Effekte
    effect_actions: List[Dict[str, Any]] = field(default_factory=list)
    
    # Für komplexe Karten (später)
    effect_function: Optional[str] = None  # Name der Funktion in vale_card_effects.py
    can_execute_function: Optional[str] = None
    
    # Metadaten
    family: str = ""
    notes: str = ""
    
    def has_simple_effect(self) -> bool:
        """Ist der Effekt automatisch ausführbar?"""
        return len(self.effect_actions) > 0 and self.effect_function is None
    
    def has_complex_effect(self) -> bool:
        """Braucht der Effekt Decision-System?"""
        return self.effect_function is not None


# ===== ACTION TYPES DOKUMENTATION =====
"""
Verfügbare Action Types:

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
    CardData("fire_001", "Gehörnter Salamander", Element.FIRE, 2, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "add_stones", "stones": [1, 1, 1, 1]}
        ],
        family="Salamander"),
    
    CardData("fire_002", "Inkubus", Element.FIRE, 2, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"cost_lte": 2}}
        ],
        family="Dämon",
        notes="Zählt sich selbst mit"),
    
    CardData("fire_003", "Hestia", Element.FIRE, 0, EffectTiming.PERSISTENT,
        effect_actions=[
            {"type": "expand_stone_slots", "additional": 2}
        ],
        family="Gottheit",
        notes="Wird bei Beschwörung ausgeführt (PERSISTENT = sofort aktiv)"),
    
    CardData("fire_004", "Wichtel", Element.FIRE, 0, EffectTiming.IMMEDIATE_ACTIVATION,
        effect_actions=[
            {"type": "add_stones", "stones": [1, 1]}  # IMMEDIATE Teil
        ],
        family="Kleinkreatur",
        notes="ACTIVATION Teil braucht Decision-System (später)"),
    
    CardData("fire_005", "Agni", Element.FIRE, 4, EffectTiming.PERSISTENT,
        effect_actions=[
            {"type": "add_stone_modifier", "base_type": 1, "modifier": 1}
        ],
        family="Gottheit",
        notes="[1] Steine haben Wert 2"),
    
    CardData("fire_006", "Salamander", Element.FIRE, 1, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "add_stones", "stones": [1]},
            {"type": "add_vp", "amount": 1}
        ],
        family="Salamander"),
    
    CardData("fire_007", "Sukkubus", Element.FIRE, 0, EffectTiming.IMMEDIATE,
        effect_function="effect_sukkubus",  # KOMPLEX: Braucht Prüfung auf 1,2,3,4
        family="Dämon",
        notes="Komplexe Bedingung: Hat Kosten 1 UND 2 UND 3 UND 4"),
    
    CardData("fire_008", "Lavariese", Element.FIRE, 3, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"element": "FIRE"}}
        ],
        family="Elementar"),
    
    CardData("fire_009", "Phönix", Element.FIRE, 3, EffectTiming.PERSISTENT,
        effect_function="effect_phoenix",  # KOMPLEX: Event-basiert
        family="Mythisch",
        notes="Event-System: Trigger bei Beschwörung mit [1]"),
    
    CardData("fire_010", "Asmodeus", Element.FIRE, 4, EffectTiming.ACTIVATION,
        effect_function="effect_asmodeus",
        can_execute_function="can_execute_asmodeus",
        family="Dämon",
        notes="KOMPLEX: Decision - wähle Kreatur zum Zurückrufen"),
    
    CardData("fire_011", "Flammenfuchs", Element.FIRE, 1, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 1, "filter": {"location": "hand"}}
        ],
        family="Tier",
        notes="Zählt Kreaturen auf HAND, nicht Tableau"),
    
    CardData("fire_012", "Balog", Element.FIRE, 4, EffectTiming.ACTIVATION,
        effect_function="effect_balog",
        family="Dämon",
        notes="KOMPLEX: Decision - Zurückrufen von FIRE mit IMMEDIATE"),
    
    CardData("fire_013", "Surtur", Element.FIRE, 4, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_element", "vp_per": 2}
        ],
        family="Gottheit"),
    
    CardData("fire_014", "Brennender Schädel", Element.FIRE, 3, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "remove_stones", "base_type": 1, "count": 1},
            {"type": "add_vp", "amount": 3}
        ],
        can_execute_function="can_execute_brennender_schaedel",
        family="Untot",
        notes="Braucht mindestens 1×[1]"),
    
    CardData("fire_015", "Ifrit", Element.FIRE, 2, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_stones_per_creature", "stone_type": 1, "filter": {"location": "tableau"}}
        ],
        family="Elementar",
        notes="Erhalte [1] für jede Kreatur im Tableau"),
]

# ===== WASSER-KARTEN (15) =====
WATER_CARDS = [
    CardData("water_001", "Wassergeist", Element.WATER, 1, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "add_vp_per_stone", "vp_per": 1, "base_type": 3, "use_value": False}
        ],
        family="Geist",
        notes="Zählt ANZAHL der [3], nicht Wert"),
    
    CardData("water_002", "Charybdis", Element.WATER, 5, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "remove_stones", "base_type": 3, "count": 1},
            {"type": "add_vp", "amount": 5}
        ],
        can_execute_function="can_execute_charybdis",
        family="Monstrum",
        notes="Braucht mindestens 1×[3]"),
    
    CardData("water_003", "Undine", Element.WATER, 1, EffectTiming.IMMEDIATE_ACTIVATION,
        effect_actions=[
            {"type": "add_stones", "stones": [3]}  # IMMEDIATE Teil
        ],
        family="Elementar",
        notes="ACTIVATION = recall_self, später mit Decision"),
    
    CardData("water_004", "Erhabene Yuki Onna", Element.WATER, 3, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_stone", "vp_per": 1, "base_type": 3, "use_value": True}
        ],
        family="Geist",
        notes="Summiert WERTE aller [3]"),
    
    CardData("water_005", "Hae Tae", Element.WATER, 3, EffectTiming.PERSISTENT,
        effect_function="effect_hae_tae",  # KOMPLEX: Swap-Modifier
        family="Mythisch",
        notes="[3]↔[6] Swap - braucht speziellen Modifier"),
    
    CardData("water_006", "Poseidon", Element.WATER, 7, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 3, "filter": {"element": "WATER"}}
        ],
        family="Gottheit"),
    
    CardData("water_007", "Yuki Onna", Element.WATER, 0, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "clear_all_stones_for_vp"}
        ],
        family="Geist",
        notes="Lege ALLE Steine ab, erhalte VP = Wert"),
    
    CardData("water_008", "Hydra", Element.WATER, 4, EffectTiming.IMMEDIATE,
        effect_function="effect_hydra",
        family="Monstrum",
        notes="KOMPLEX: Wähle 2 von 4 Optionen"),
    
    CardData("water_009", "Kappa", Element.WATER, 1, EffectTiming.PERSISTENT,
        effect_function="effect_kappa",  # KOMPLEX: Event-basiert
        family="Yokai",
        notes="Event-System: Trigger bei Beschwörung mit [3]"),
    
    CardData("water_010", "Schneckenmaid", Element.WATER, 3, EffectTiming.ACTIVATION,
        effect_function="effect_schneckenmaid",
        can_execute_function="can_execute_schneckenmaid",
        family="Humanoid",
        notes="KOMPLEX: Wähle [3]→[6] oder [6]→3×[3]"),
    
    CardData("water_011", "Königin der Undinen", Element.WATER, 3, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "add_stones", "stones": [3]}
        ],
        family="Elementar"),
    
    CardData("water_012", "Triton", Element.WATER, 4, EffectTiming.PERSISTENT,
        effect_function="effect_triton",  # KOMPLEX: Event-basiert (Draft-Phase)
        family="Humanoid",
        notes="Event-System: Trigger beim Zähmen von WATER"),
    
    CardData("water_013", "Leviathan", Element.WATER, 4, EffectTiming.IMMEDIATE,
        effect_function="effect_leviathan",
        can_execute_function="can_execute_leviathan",
        family="Monstrum",
        notes="KOMPLEX: Gegner wählen + DRAGON ablegen"),
    
    CardData("water_014", "Wasserriese", Element.WATER, 4, EffectTiming.IMMEDIATE_PERSISTENT,
        effect_actions=[
            {"type": "add_stones", "stones": [3, 3]},  # IMMEDIATE
            {"type": "add_stone_modifier", "base_type": 3, "modifier": 1},  # PERSISTENT
            {"type": "add_stone_modifier", "base_type": 6, "modifier": 1}   # PERSISTENT
        ],
        family="Riese",
        notes="[3] und [6] haben +1 Wert"),
    
    CardData("water_015", "Nessie", Element.WATER, 2, EffectTiming.ACTIVATION,
        effect_function="effect_nessie",  # Braucht Prüfung auf DRAGON
        family="Monstrum",
        notes="VP nur wenn KEIN DRAGON im Tableau"),
]

# ===== ERDE-KARTEN (15) =====
EARTH_CARDS = [
    CardData("earth_001", "Goblin", Element.EARTH, 1, EffectTiming.ACTIVATION,
        effect_function="effect_goblin",
        family="Goblinoid",
        notes="KOMPLEX: Wähle Gegner, der VP verliert"),
    
    CardData("earth_002", "Schlammiger Schleim", Element.EARTH, 6, EffectTiming.IMMEDIATE_ACTIVATION,
        effect_actions=[
            {"type": "add_vp", "amount": 6}  # IMMEDIATE
        ],
        family="Schleim",
        notes="ACTIVATION = recall_self"),
    
    CardData("earth_003", "Troll", Element.EARTH, 3, EffectTiming.ACTIVATION,
        effect_function="effect_troll",  # Braucht Prüfung auf [6]
        family="Riese",
        notes="VP nur wenn mindestens 1×[6] vorhanden"),
    
    CardData("earth_004", "Steingolem", Element.EARTH, 6, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "swap_all_stones", "to_base_type": 6}
        ],
        family="Golem",
        notes="ALLE Steine werden zu [6]"),
    
    CardData("earth_005", "Junger Waldgeist", Element.EARTH, 0, EffectTiming.IMMEDIATE,
        effect_function="effect_junger_waldgeist",
        can_execute_function="can_execute_junger_waldgeist",
        family="Geist",
        notes="KOMPLEX: 1 ablegen, 1 kostenlos beschwören"),
    
    CardData("earth_006", "Wasserspeier", Element.EARTH, 2, EffectTiming.PERSISTENT,
        effect_function="effect_wasserspeier",  # KOMPLEX: Event-basiert
        family="Konstrukt",
        notes="Event-System: Trigger bei Beschwörung mit [6]"),
    
    CardData("earth_007", "Goblinsoldat", Element.EARTH, 4, EffectTiming.ACTIVATION,
        effect_function="effect_goblinsoldat",  # Braucht Vergleich mit Gegnern
        family="Goblinoid",
        notes="VP-Swing: +4 oder -4"),
    
    CardData("earth_008", "Mimik", Element.EARTH, 6, EffectTiming.ACTIVATION,
        effect_function="effect_mimik",
        can_execute_function="can_execute_mimik",
        family="Konstrukt",
        notes="KOMPLEX: Wähle EARTH vom Discard"),
    
    CardData("earth_009", "Zerberus", Element.EARTH, 5, EffectTiming.IMMEDIATE,
        effect_function="effect_zerberus",
        family="Monstrum",
        notes="KOMPLEX: Wähle bis zu 3 zum Ablegen"),
    
    CardData("earth_010", "Behemoth", Element.EARTH, 9, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_element", "vp_per": 3}
        ],
        family="Monstrum"),
    
    CardData("earth_011", "Basilisk", Element.EARTH, 3, EffectTiming.ACTIVATION,
        effect_function="effect_basilisk",
        family="Monstrum",
        notes="KOMPLEX: Wähle VP→Stein Trade"),
    
    CardData("earth_012", "Sandriese", Element.EARTH, 10, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 4, "filter": {"element": "EARTH"}}
        ],
        family="Riese"),
    
    CardData("earth_013", "Medusa", Element.EARTH, 4, EffectTiming.ACTIVATION,
        effect_function="effect_medusa",
        can_execute_function="can_execute_medusa",
        family="Monstrum",
        notes="KOMPLEX: Karte von Hand ablegen für [6]"),
    
    CardData("earth_014", "Felsengolem", Element.EARTH, 6, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_stone", "vp_per": 1, "base_type": 6, "use_value": True}
        ],
        family="Golem",
        notes="Summiert WERTE aller [6]"),
    
    CardData("earth_015", "Waldgeist", Element.EARTH, 2, EffectTiming.IMMEDIATE,
        effect_function="effect_waldgeist",
        can_execute_function="can_execute_waldgeist",
        family="Geist",
        notes="KOMPLEX: Karte ablegen, VP = Kosten"),
]

# ===== LUFT-KARTEN (15) =====
AIR_CARDS = [
    CardData("air_001", "Erhabener Djinn", Element.AIR, 5, EffectTiming.ACTIVATION,
        effect_function="effect_erhabener_djinn",
        family="Djinn",
        notes="KOMPLEX: Kopiere ACTIVATION von anderer Kreatur"),
    
    CardData("air_002", "Odin", Element.AIR, 6, EffectTiming.ACTIVATION,
        effect_function="effect_odin",  # Braucht Prüfung Handgröße
        family="Gottheit",
        notes="<6 Karten: VP, sonst: [6]"),
    
    CardData("air_003", "Djinn", Element.AIR, 4, EffectTiming.IMMEDIATE,
        effect_function="effect_djinn",
        family="Djinn",
        notes="KOMPLEX: Aktiviere ALLE ACTIVATION Effekte"),
    
    CardData("air_004", "Freyja", Element.AIR, 7, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 1, "filter": {"has_timing": "ACTIVATION"}}
        ],
        family="Gottheit",
        notes="Zählt Kreaturen mit ACTIVATION"),
    
    CardData("air_005", "Qilin", Element.AIR, 10, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"location": "tableau"}}
        ],
        family="Mythisch"),
    
    CardData("air_006", "Rudra", Element.AIR, 8, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 2, "filter": {"location": "hand"}}
        ],
        family="Gottheit"),
    
    CardData("air_007", "Luftgeist", Element.AIR, 3, EffectTiming.IMMEDIATE_ACTIVATION,
        effect_actions=[
            {"type": "draw", "count": 1}  # IMMEDIATE
        ],
        family="Geist",
        notes="ACTIVATION = recall_self"),
    
    CardData("air_008", "Sylphe", Element.AIR, 4, EffectTiming.IMMEDIATE_PERSISTENT,
        effect_actions=[
            {"type": "draw", "count": 1}  # IMMEDIATE
        ],
        family="Elementar",
        notes="PERSISTENT = Event (VP bei Beschwörung)"),
    
    CardData("air_009", "Harpyie", Element.AIR, 3, EffectTiming.ACTIVATION,
        effect_function="effect_harpyie",  # Braucht Vergleich Hand==Tableau
        family="Vogel",
        notes="VP nur wenn Hand-Größe == Tableau-Größe"),
    
    CardData("air_010", "Greif", Element.AIR, 7, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "draw", "count": 1}
        ],
        family="Mythisch"),
    
    CardData("air_011", "Pegasus", Element.AIR, 3, EffectTiming.IMMEDIATE_PERSISTENT,
        effect_actions=[
            {"type": "draw", "count": 1},  # IMMEDIATE
            {"type": "add_cost_modifier", "amount": -1}  # PERSISTENT
        ],
        family="Mythisch",
        notes="Beschwörungskosten -1"),
    
    CardData("air_012", "Boreas", Element.AIR, 4, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_stones_per_creature", "stone_type": 1, "filter": {"element": "AIR"}},
            {"type": "recall_self"}
        ],
        family="Gottheit",
        notes="Erhalte [1] pro AIR, dann zurück auf Hand"),
    
    CardData("air_013", "Hippogreif", Element.AIR, 4, EffectTiming.IMMEDIATE_PERSISTENT,
        effect_actions=[
            {"type": "draw", "count": 1},  # IMMEDIATE
            {"type": "add_cost_modifier", "amount": -2, "filter": {"element": "AIR"}}  # PERSISTENT
        ],
        family="Mythisch",
        notes="AIR Beschwörungskosten -2"),
    
    CardData("air_014", "Walküre", Element.AIR, 5, EffectTiming.ACTIVATION,
        effect_actions=[
            {"type": "add_stones_per_element", "stone_type": 1}
        ],
        family="Gottheit",
        notes="Erhalte [1] pro verschiedenes Element"),
    
    CardData("air_015", "Tengu", Element.AIR, 3, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp", "amount": 6},
            {"type": "move_to_deck"}
        ],
        family="Yokai",
        notes="Geht auf Deck statt Discard"),
]

# ===== DRACHEN-KARTEN (10) =====
DRAGON_CARDS = [
    CardData("dragon_001", "Eternity", Element.DRAGON, 12, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_element", "vp_per": 4}
        ],
        family="Urdrache"),
    
    CardData("dragon_002", "Gust", Element.DRAGON, 8, EffectTiming.IMMEDIATE,
        effect_function="effect_gust",
        can_execute_function="can_execute_gust",
        family="Elementardrache",
        notes="KOMPLEX: Gegner wählen + EARTH ablegen"),
    
    CardData("dragon_003", "Ember", Element.DRAGON, 7, EffectTiming.IMMEDIATE,
        effect_function="effect_ember",
        can_execute_function="can_execute_ember",
        family="Elementardrache",
        notes="KOMPLEX: Gegner wählen + WATER ablegen"),
    
    CardData("dragon_004", "Drachenei", Element.DRAGON, 3, EffectTiming.IMMEDIATE,
        effect_function="effect_drachenei",
        can_execute_function="can_execute_drachenei",
        family="Spezial",
        notes="KOMPLEX: Sich selbst ablegen, DRAGON kostenlos beschwören"),
    
    CardData("dragon_005", "Willow", Element.DRAGON, 10, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_stones", "stones": [1, 3, 6]},
            {"type": "add_vp", "amount": 3},
            {"type": "draw", "count": 1}
        ],
        family="Naturdrache"),
    
    CardData("dragon_006", "Scorch", Element.DRAGON, 9, EffectTiming.IMMEDIATE,
        effect_function="effect_scorch",
        family="Elementardrache",
        notes="KOMPLEX: Kopiere IMMEDIATE von anderer Kreatur"),
    
    CardData("dragon_007", "Marina", Element.DRAGON, 7, EffectTiming.IMMEDIATE,
        effect_function="effect_marina",
        can_execute_function="can_execute_marina",
        family="Elementardrache",
        notes="KOMPLEX: Gegner wählen + FIRE ablegen"),
    
    CardData("dragon_008", "Tidal", Element.DRAGON, 5, EffectTiming.IMMEDIATE,
        effect_actions=[
            {"type": "add_vp_per_creature", "vp_per": 5, "filter": {"element": "DRAGON"}}
        ],
        family="Elementardrache"),
    
    CardData("dragon_009", "Boulder", Element.DRAGON, 8, EffectTiming.IMMEDIATE,
        effect_function="effect_boulder",
        can_execute_function="can_execute_boulder",
        family="Elementardrache",
        notes="KOMPLEX: Gegner wählen + AIR ablegen"),
    
    CardData("dragon_010", "Aeris", Element.DRAGON, 9, EffectTiming.IMMEDIATE,
        effect_function="effect_aeris",
        can_execute_function="can_execute_aeris",
        family="Winddrache",
        notes="KOMPLEX: Andere Kreatur zurückrufen, VP = Kosten"),
]

# ===== ZUSAMMENFASSUNG =====
ALL_CARDS = FIRE_CARDS + WATER_CARDS + EARTH_CARDS + AIR_CARDS + DRAGON_CARDS

# Index für schnellen Zugriff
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
    print(f"✅ Gesamt: {STATS['total']}/70 Karten\n")
    
    print(f"📊 Einfache Karten (Auto):    {STATS['simple']}")
    print(f"🧩 Komplexe Karten (Decision): {STATS['complex']}\n")
    
    print("Nach Element:")
    for element, count in STATS['by_element'].items():
        expected = 10 if element == "DRAGON" else 15
        status = "✅" if count == expected else "❌"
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
