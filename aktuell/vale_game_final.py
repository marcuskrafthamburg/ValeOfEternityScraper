"""
Vale of Eternity - Game Engine
Funktionierende Implementierung mit allen Spielmechaniken
"""

# Imports
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Dict, Any
import random
import copy

# Import CardData aus Datenbank
from vale_cards_database import CardData, Element, EffectTiming

# ===== ENTSCHEIDUNGS-SYSTEM =====
@dataclass
class Decision:
    """Reprsentiert eine Entscheidung die ein Spieler treffen muss"""
    decision_type: str  # "choose_options", "choose_card", "choose_stones", "choose_player", etc.
    prompt: str  # Was soll der Spieler tun?
    options: List[Any]  # Verfgbare Optionen
    min_choices: int = 1  # Minimum Anzahl Wahlen
    max_choices: int = 1  # Maximum Anzahl Wahlen
    player_id: int = 0  # Welcher Spieler muss entscheiden
    context: Dict[str, Any] = field(default_factory=dict)  # Zustzliche Infos

# Imports
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Dict, Any
import random

# Import CardData aus Datenbank
from vale_cards_database import CardData, Element, EffectTiming

# ===== ENTSCHEIDUNGS-SYSTEM =====
@dataclass
class Stone:
    """Ein Runenstein mit Typ"""
    base_type: int  # 1, 3 oder 6 (bestimmt Farbe/Typ)

# ===== SPIELER =====
@dataclass
class Player:
    """Ein Spieler"""
    name: str
    id: int
    
    # Karten
    drafted_cards: List[CardData] = field(default_factory=list)  # Nach Draft, vor Action
    hand: List[CardData] = field(default_factory=list)
    tableau: List[CardData] = field(default_factory=list)
    
    # Ressourcen (None = leerer Slot)
    stones: List[Optional[Stone]] = field(default_factory=lambda: [None, None, None, None])
    max_stone_slots: int = 4
    
    # Stein-Werte (dynamisch durch PERSISTENT Karten)
    stone_values: Dict[int, int] = field(default_factory=lambda: {1: 1, 3: 3, 6: 6})
    
    # Kosten-Modifier (durch PERSISTENT Karten wie Pegasus)
    cost_modifier: int = 0  # Negative Werte = billiger
    
    # Siegpunkte
    victory_points: int = 0
    
    # Tableau-Gre (erhht sich jede Runde)
    max_tableau_size: int = 1
    
    def get_stone_value(self) -> int:
        """Gesamtwert aller Steine"""
        return sum(self.stone_values[s.base_type] for s in self.stones if s is not None)
    
    def can_afford(self, cost: int) -> bool:
        """Kann Spieler sich etwas leisten?"""
        return self.get_stone_value() >= cost
    
    def get_card_cost(self, card: CardData) -> int:
        """Berechne tatsächliche Kosten einer Karte (mit Modifiern)"""
        base_cost = card.cost
        modified_cost = base_cost + self.cost_modifier
        return max(0, modified_cost)  # Mindestens 0
    
    def add_stones(self, stone_types: List[int]) -> List[int]:
        """
        Fge Steine hinzu.
        Returns: Liste der Typen die nicht platziert werden konnten
        """
        overflow = []
        for stone_type in stone_types:
            # Suche freien Slot
            placed = False
            for i in range(len(self.stones)):
                if self.stones[i] is None:
                    self.stones[i] = Stone(base_type=stone_type)
                    placed = True
                    break
            
            if not placed:
                overflow.append(stone_type)
        
        return overflow
    
    def replace_stone(self, slot_index: int, stone_type: int):
        """Ersetze einen Stein in einem bestimmten Slot"""
        if 0 <= slot_index < len(self.stones):
            self.stones[slot_index] = Stone(base_type=stone_type)
    
    def spend_stones(self, stone_indices: List[int]) -> int:
        """
        Gib ausgewhlte Steine aus (kein Rckgeld!)
        Returns: Gesamtwert der ausgegebenen Steine
        """
        total = 0
        for idx in stone_indices:
            if 0 <= idx < len(self.stones) and self.stones[idx] is not None:
                total += self.stone_values[self.stones[idx].base_type]
                self.stones[idx] = None  # Slot wird leer
        return total
    
    def get_stones_info(self) -> List[Optional[tuple]]:
        """Gibt Liste der Stein-Infos zurck (type, value) oder None fr leere Slots"""
        return [(s.base_type, self.stone_values[s.base_type]) if s else None for s in self.stones]
    
    def apply_stone_modifiers(self):
        """
        Berechne stone_values und cost_modifier basierend auf PERSISTENT Karten im Tableau
        Wird aufgerufen nach summon/free von PERSISTENT Karten
        """
        # Reset zu Standardwerten
        self.stone_values = {1: 1, 3: 3, 6: 6}
        self.cost_modifier = 0
        
        # Durchlaufe alle PERSISTENT Karten und wende Modifikatoren an
        for card in self.tableau:
            if not card.has_timing(EffectTiming.PERSISTENT):
                continue
            
            # === STONE MODIFIERS ===
            
            # Agni: [1] → Wert 2
            if card.name == "Agni":
                self.stone_values[1] = 2
            
            # Hae Tae: [3][6] tauschen
            elif card.name == "Hae Tae":
                self.stone_values[3], self.stone_values[6] = self.stone_values[6], self.stone_values[3]
            
            # Wasserriese: [3] und [6] +1
            elif card.name == "Wasserriese":
                self.stone_values[3] += 1
                self.stone_values[6] += 1
            
            # === COST MODIFIERS ===
            
            # Pegasus: -1 auf alle Kosten
            elif card.name == "Pegasus":
                self.cost_modifier -= 1
            
            # Hippogreif: -2 auf LUFT Kosten (TODO: Element-spezifisch)
            elif card.name == "Hippogreif":
                self.cost_modifier -= 2  # Vereinfacht: -2 auf alles
            
            # TODO: Weitere Modifier Karten hinzufügen
    
    def expand_stone_slots(self, additional: int = 2):
        """Erweitere Stein-Slots (z.B. durch Hestia)"""
        for _ in range(additional):
            self.stones.append(None)
        self.max_stone_slots += additional
    
    def __repr__(self):
        return f"{self.name} (VP: {self.victory_points}, Stones: {self.get_stone_value()})"

# ===== SPIEL =====
class ValeGame:
    """Das Hauptspiel"""
    
    def __init__(self, player_names: List[str]):
        self.players = [Player(name, i) for i, name in enumerate(player_names)]
        
        # Start-VP-Bonus: Spieler bekommen VP basierend auf Position
        # Spieler 1 (id=0): 1 VP, Spieler 2 (id=1): 2 VP, etc.
        for player in self.players:
            player.victory_points = player.id + 1
        
        self.current_round = 1
        self.max_rounds = 10
        self.first_player_index = 0  # Startspieler rotiert jede Runde
        
        # Karten
        self.deck: List[CardData] = []
        self.market: List[CardData] = []
        self.discard: List[CardData] = []
        
        # Spielphase
        self.phase = "draft"  # draft, action, activation
        
        # Draft-State
        self.draft_order: List[int] = []
        self.draft_position: int = 0
        self.draft_selections: dict = {}
        
        # Entscheidungs-System
        self.pending_decision: Optional[Decision] = None
        self.decision_callback: Optional[Callable] = None
        
        # Initialisierung
        self._create_deck()
        self._shuffle_deck()
    
    def has_pending_decision(self) -> bool:
        """Wartet das Spiel auf eine Entscheidung?"""
        return self.pending_decision is not None
    
    def resolve_decision(self, choices: List[Any]) -> bool:
        """
        Lse eine ausstehende Entscheidung auf
        choices: Die gewhlten Optionen (Indizes oder Objekte)
        """
        if not self.pending_decision:
            return False
        
        decision = self.pending_decision
        
        # Validiere Anzahl der Wahlen
        if len(choices) < decision.min_choices or len(choices) > decision.max_choices:
            return False
        
        # Fhre Callback aus
        if self.decision_callback:
            self.decision_callback(choices)
        
        # Reset
        self.pending_decision = None
        self.decision_callback = None
        
        return True
    
    def request_decision(self, decision: Decision, callback: Callable):
        """
        Fordere eine Entscheidung an
        decision: Die Entscheidung die getroffen werden muss
        callback: Funktion die mit den Wahlen aufgerufen wird
        """
        self.pending_decision = decision
        self.decision_callback = callback
    
    # ===== EVENT-SYSTEM =====
    
    def trigger_event(self, event_name: str, context: Dict[str, Any]):
        """
        Triggere ein Event und checke alle PERSISTENT Karten im Tableau des Spielers
        
        Events:
        - "on_summon": Nach dem Beschwren einer Karte
          Context: {"player": Player, "card": CardData, "paid_stones": List[int]}
        - "on_tame": Nach dem Zhmen einer Karte
          Context: {"player": Player, "card": CardData}
        """
        player = context["player"]
        
        # Durchlaufe alle PERSISTENT Karten im Tableau
        for tableau_card in player.tableau:
            if not tableau_card.has_timing(EffectTiming.PERSISTENT):
                continue
            
            # Check welche Karte und ob sie auf dieses Event reagiert
            if event_name == "on_summon":
                # Phoenix: Bei Beschwrung mit [1]  VP
                if tableau_card.id == "fire_009":  # Phnix
                    self._trigger_phoenix(player, context)
                
                # Sylphe: Bei jeder Beschwrung  VP
                elif tableau_card.name == "Sylphe":
                    self._trigger_sylphe(player, context)
                
                # Kappa: Bei Beschwrung mit [3]  VP
                elif tableau_card.name == "Kappa":
                    self._trigger_kappa(player, context)
                
                # Wasserspeier: Bei Beschwrung mit [6]  VP
                elif tableau_card.name == "Wasserspeier":
                    self._trigger_wasserspeier(player, context)
            
            elif event_name == "on_tame":
                # Triton: Beim Zhmen von WATER  Steine
                if tableau_card.name == "Triton":
                    self._trigger_triton(player, context)
    
    def _trigger_phoenix(self, player: Player, context: Dict[str, Any]):
        """Phoenix: Immer wenn du beschwrst, erhalte [VP]1 fr jeden gezahlten [1]"""
        paid_stones = context.get("paid_stones", [])
        count_1 = sum(1 for stone_type in paid_stones if stone_type == 1)
        if count_1 > 0:
            player.victory_points += count_1
            print(f"   Phoenix triggert: +{count_1} VP (fr {count_1}[1])")
    
    def _trigger_sylphe(self, player: Player, context: Dict[str, Any]):
        """Sylphe: Immer wenn du beschwrst, erhalte [VP]1"""
        player.victory_points += 1
        print(f"   Sylphe triggert: +1 VP")
    
    def _trigger_kappa(self, player: Player, context: Dict[str, Any]):
        """Kappa: Wenn du mit [3] beschwrst, erhalte [VP]2"""
        paid_stones = context.get("paid_stones", [])
        if 3 in paid_stones:
            player.victory_points += 2
            print(f"   Kappa triggert: +2 VP (wegen [3])")
    
    def _trigger_wasserspeier(self, player: Player, context: Dict[str, Any]):
        """Wasserspeier: Wenn du mit [6] beschwrst, erhalte [VP]3"""
        paid_stones = context.get("paid_stones", [])
        if 6 in paid_stones:
            player.victory_points += 3
            print(f"   Wasserspeier triggert: +3 VP (wegen [6])")
    
    def _trigger_triton(self, player: Player, context: Dict[str, Any]):
        """Triton: Wenn du [WATER] zhmst, erhalte [3],[3]"""
        card = context.get("card")
        if card and card.element == Element.WATER:
            overflow = player.add_stones([3, 3])
            if overflow:
                self._handle_stone_overflow(player, overflow)
            print(f"   Triton triggert: +[3],[3] (wegen WATER gezhmt)")

    
    # ===== GRUNDFUNKTIONEN FR KARTENEFFEKTE =====
    
    def add_stones(self, player: Player, stone_types: List[int]):
        """1. Fge Runensteine hinzu (wendet Modifikatoren an)"""
        player.add_stones(stone_types)
    
    def add_vp(self, player: Player, amount: int):
        """2. Fge Victory Points hinzu"""
        player.victory_points += amount
    
    def add_vp_per_creature(self, player: Player, vp_per: int, filter_dict: Optional[Dict] = None):
        """3. VP basierend auf Kreaturen-Anzahl mit optionalem Filter"""
        creatures = player.tableau
        
        if filter_dict:
            # Filter: cost_lte (Kosten <= X)
            if "cost_lte" in filter_dict:
                creatures = [c for c in creatures if c.cost <= filter_dict["cost_lte"]]
            
            # Filter: element (bestimmtes Element)
            if "element" in filter_dict:
                element = filter_dict["element"]
                if isinstance(element, str):
                    element = Element[element.upper()]
                creatures = [c for c in creatures if c.element == element]
            
            # Filter: location (hand oder tableau)
            if "location" in filter_dict:
                if filter_dict["location"] == "hand":
                    creatures = player.hand
                elif filter_dict["location"] == "tableau":
                    creatures = player.tableau
        
        count = len(creatures)
        player.victory_points += count * vp_per
    
    def add_vp_per_element(self, player: Player, vp_per: int):
        """4. VP basierend auf verschiedenen Elementen"""
        elements = set(card.element for card in player.tableau)
        player.victory_points += len(elements) * vp_per
    
    def add_vp_per_stone(self, player: Player, vp_per: int, base_type: int, use_value: bool = False):
        """5. VP basierend auf Steinen (Anzahl oder Wert)"""
        if use_value:
            # Summiere WERTE aller Steine mit diesem base_type
            total = sum(player.stone_values[stone.base_type] for stone in player.stones 
                       if stone and stone.base_type == base_type)
            player.victory_points += total * vp_per
        else:
            # Zhle ANZAHL der Steine mit diesem base_type
            count = sum(1 for stone in player.stones 
                       if stone and stone.base_type == base_type)
            player.victory_points += count * vp_per
    
    def draw(self, player: Player, count: int = 1):
        """6. Ziehe Karten vom Deck"""
        for _ in range(count):
            if self.deck:
                card = self.deck.pop()
                player.hand.append(card)
    
    def recall(self, player: Player, card: CardData):
        """7. Rufe Karte aus Auslage zurck auf Hand"""
        if card in player.tableau:
            player.tableau.remove(card)
            player.hand.append(card)
    
    def discard_from_hand(self, player: Player, card: CardData):
        """8. Lege Karte von Hand ab"""
        if card in player.hand:
            player.hand.remove(card)
            self.discard.append(card)
    
    def discard_from_tableau(self, player: Player, cards: List[CardData]):
        """9. Lege Karten aus Auslage ab"""
        for card in cards:
            if card in player.tableau:
                player.tableau.remove(card)
                self.discard.append(card)
    
    def remove_stones(self, player: Player, base_type: int, count: int):
        """10. Entferne Runensteine mit bestimmtem base_type"""
        removed = 0
        for i in range(len(player.stones)):
            if removed >= count:
                break
            if player.stones[i] and player.stones[i].base_type == base_type:
                player.stones[i] = None
                removed += 1
    
    def transform_stones(self, player: Player, base_type: int, new_value: int):
        """11. ndere VALUE aller Steine mit bestimmtem base_type (fr Modifier)"""
        for stone in player.stones:
            if stone and stone.base_type == base_type:
                stone.value = new_value
    
    def swap_stones(self, player: Player, from_base_type: int, to_base_type: int, count: int):
        """12. ndere BASE_TYPE von Steinen (z.B. Schneckenmaid)"""
        swapped = 0
        
        # Spezialfall: [6]  3[3]
        if from_base_type == 6 and to_base_type == 3 and count == 3:
            # Finde ersten [6]
            for i in range(len(player.stones)):
                if player.stones[i] and player.stones[i].base_type == 6:
                    player.stones[i] = None  # Entferne [6]
                    # Fge 3[3] hinzu
                    self.add_stones(player, [3, 3, 3])
                    return
        
        # Normaler Fall: Tausche count Steine
        for i in range(len(player.stones)):
            if swapped >= count:
                break
            if player.stones[i] and player.stones[i].base_type == from_base_type:
                # Tausche base_type und setze neuen Wert
                modifier = player.stone_modifiers.get(to_base_type, 0)
                player.stones[i] = Stone(base_type=to_base_type, value=to_base_type + modifier)
                swapped += 1
    
    def swap_all_stones(self, player: Player, to_base_type: int):
        """Spezialfall fr Steingolem: Tausche ALLE Steine zu einem Typ"""
        modifier = player.stone_modifiers.get(to_base_type, 0)
        for i in range(len(player.stones)):
            if player.stones[i]:
                player.stones[i] = Stone(base_type=to_base_type, value=to_base_type + modifier)
    
    # ===== ENDE GRUNDFUNKTIONEN =====
    
    # ===== EFFEKT-INTERPRETER =====
    
    def execute_card_effect(self, card: CardData, player: Player, timing: EffectTiming):
        """
        Fhrt Karteneffekt aus fr gegebenes Timing
        Interpretiert effect_actions und ruft entsprechende Grundfunktionen auf
        """
        # Für Karten mit IMMEDIATE + ACTIVATION:
        # - effect_actions werden nur bei IMMEDIATE ausgeführt
        # - effect_function wird beim richtigen Timing ausgeführt
        
        # Action-Types und ihre Timings
        IMMEDIATE_ACTIONS = ["add_stones", "add_vp", "add_vp_per_creature", "add_vp_per_element",
                            "add_vp_per_stone", "draw", "recall_self", "remove_stones",
                            "swap_all_stones", "clear_all_stones_for_vp", "add_stones_per_creature",
                            "add_stones_per_element", "move_to_deck"]
        
        PERSISTENT_ACTIONS = ["add_stone_modifier", "add_cost_modifier", "expand_stone_slots"]
        
        # Durchlaufe alle effect_actions
        if card.effect_actions:
            for action in card.effect_actions:
                action_type = action["type"]
                
                # Prüfe ob diese Action zum aktuellen Timing passt
                should_execute = False
                
                if action_type in IMMEDIATE_ACTIONS and timing == EffectTiming.IMMEDIATE:
                    should_execute = True
                elif action_type in PERSISTENT_ACTIONS and timing == EffectTiming.PERSISTENT:
                    should_execute = True
                
                if not should_execute:
                    continue  # Skip diese Action
            
                # 1. add_stones
                if action_type == "add_stones":
                    stones = action["stones"]
                    self.add_stones(player, stones)
                    stones_str = ", ".join([f"[{s}]" for s in stones])
                    print(f"   >> Erhalte {stones_str}")
            
                # 2. add_vp
                elif action_type == "add_vp":
                    amount = action["amount"]
                    self.add_vp(player, amount)
                    print(f"   >> Erhalte {amount} VP")
            
                # 3. add_vp_per_creature
                elif action_type == "add_vp_per_creature":
                    filter_dict = action.get("filter", None)
                    self.add_vp_per_creature(player, action["vp_per"], filter_dict)
            
                # 4. add_vp_per_element
                elif action_type == "add_vp_per_element":
                    self.add_vp_per_element(player, action["vp_per"])
            
                # 5. add_vp_per_stone
                elif action_type == "add_vp_per_stone":
                    use_value = action.get("use_value", False)
                    self.add_vp_per_stone(player, action["vp_per"], action["base_type"], use_value)
            
                # 6. draw
                elif action_type == "draw":
                    count = action.get("count", 1)
                    self.draw(player, count)
            
                # 7. recall_self
                elif action_type == "recall_self":
                    self.recall(player, card)
            
                # 8. remove_stones
                elif action_type == "remove_stones":
                    self.remove_stones(player, action["base_type"], action["count"])
            
                # 9. swap_all_stones
                elif action_type == "swap_all_stones":
                    self.swap_all_stones(player, action["to_base_type"])
            
                # 10. clear_all_stones_for_vp
                elif action_type == "clear_all_stones_for_vp":
                    # Yuki Onna: Lege alle Steine ab, erhalte VP = Wert
                    total = player.get_stone_value()
                    player.stones = [None] * len(player.stones)
                    player.victory_points += total
            
                # 11. add_stones_per_creature
                elif action_type == "add_stones_per_creature":
                    # Flammenfuchs, Boreas: Erhalte [X] fr jede Kreatur
                    stone_type = action["stone_type"]
                    location = action.get("location", "hand")
                    creatures = player.hand if location == "hand" else player.tableau
                
                    # Filter nach Element wenn vorhanden
                    if "element" in action:
                        element = action["element"]
                        if isinstance(element, str):
                            from vale_cards_database import Element
                            element = Element[element.upper()]
                        creatures = [c for c in creatures if c.element == element]
                
                    count = len(creatures)
                    self.add_stones(player, [stone_type] * count)
            
                # 12. add_stones_per_element
                elif action_type == "add_stones_per_element":
                    # Walkre: Erhalte [1] fr jedes verschiedene Element
                    stone_type = action["stone_type"]
                    elements = set(card.element for card in player.tableau)
                    count = len(elements)
                    self.add_stones(player, [stone_type] * count)
            
                # 13. move_to_deck
                elif action_type == "move_to_deck":
                    # Tengu: Lege auf Deck
                    if card in player.tableau:
                        player.tableau.remove(card)
                        self.deck.append(card)
            
                # 14. expand_stone_slots
                elif action_type == "expand_stone_slots":
                    # Hestia: Erweitere Stein-Slots
                    additional = action.get("additional", 2)
                    player.expand_stone_slots(additional)
            
                # PERSISTENT modifiers werden nur gecheckt, nicht ausgefï¿½ï¿½hrt
                elif action_type in ["add_stone_modifier", "add_cost_modifier"]:
                    pass  # Diese werden Ã¼ber apply_stone_modifiers gehandhabt
            
                else:
                    print(f" Unbekannter action type: {action_type}")
        
        
        # Führe effect_function aus wenn vorhanden (NUR beim richtigen Timing!)
        if card.effect_function:
            # Für Karten mit IMMEDIATE + ACTIVATION:
            # - effect_actions = IMMEDIATE
            # - effect_function = ACTIVATION
            should_execute = False
            
            if len(card.timings) > 1 and EffectTiming.IMMEDIATE in card.timings and EffectTiming.ACTIVATION in card.timings:
                # Karten wie Wichtel, Undine, Schlammiger Schleim, Luftgeist
                should_execute = (timing == EffectTiming.ACTIVATION)
            else:
                # Normale Karten mit nur einem Timing
                should_execute = True
            
            if should_execute:
                try:
                    from vale_card_effects_final import CARD_EFFECTS
                    effect_func = CARD_EFFECTS.get(card.effect_function)
                    if effect_func:
                        effect_func(self, player)
                    else:
                        print(f" Funktion '{card.effect_function}' nicht in CARD_EFFECTS gefunden")
                except Exception as e:
                    print(f" Fehler beim Ausfhren von '{card.effect_function}': {e}")
    
    
    # ===== ENDE EFFEKT-INTERPRETER =====
    
    def _create_deck(self):
        """Erstelle Deck mit allen 70 Karten aus Datenbank"""
        from vale_cards_database import ALL_CARDS
        
        # Kopiere alle Karten aus Datenbank
        self.deck = ALL_CARDS.copy()
        
        print(f" Deck erstellt mit {len(self.deck)} Karten aus Datenbank")
    
    def _shuffle_deck(self):
        """Mische das Deck"""
        random.shuffle(self.deck)
    
    def start_draft_phase(self):
        """Starte Draft-Phase"""
        self.phase = "draft"
        cards_per_player = 2
        
        # Berechne Startspieler basierend auf aktueller Runde
        # Runde 1: Spieler 0, Runde 2: Spieler 1, etc.
        self.first_player_index = (self.current_round - 1) % len(self.players)
        
        # Ziehe Karten auf den Markt
        self.market = []
        for _ in range(len(self.players) * cards_per_player):
            if self.deck:
                self.market.append(self.deck.pop())
        
        # Snake-Draft Reihenfolge basierend auf first_player_index
        # Beispiel: 3 Spieler, first_player_index=1
        # -> Draft-Order = [1, 2, 0, 0, 2, 1]
        player_ids = list(range(len(self.players)))
        rotated_ids = player_ids[self.first_player_index:] + player_ids[:self.first_player_index]
        self.draft_order = rotated_ids + rotated_ids[::-1]
        self.draft_position = 0
        
        # Reset Selections
        self.draft_selections = {p.id: [] for p in self.players}
    
    def get_current_draft_player(self) -> Optional[Player]:
        """Wer ist dran beim Draft?"""
        if self.phase != "draft" or self.draft_position >= len(self.draft_order):
            return None
        return self.players[self.draft_order[self.draft_position]]
    
    def draft_pick(self, card: CardData) -> bool:
        """Spieler whlt Karte im Draft"""
        if self.phase != "draft":
            return False
        
        current_player = self.get_current_draft_player()
        if not current_player:
            return False
        
        if card not in self.market:
            return False
        
        # Whle Karte
        self.draft_selections[current_player.id].append(card)
        self.market.remove(card)
        
        # Nchster Pick
        self.draft_position += 1
        
        # Draft fertig?
        if self.draft_position >= len(self.draft_order):
            self._finish_draft()
        
        return True
    
    def _finish_draft(self):
        """Beende Draft-Phase"""
        # Karten in drafted_cards (NICHT hand!)
        for player_id, cards in self.draft_selections.items():
            player = self.players[player_id]
            player.drafted_cards.extend(cards)
        
        # Zur Action-Phase
        self.phase = "action"
    
    def sell_card(self, player: Player, card: CardData) -> bool:
        """Verkaufe Karte fuer Ressourcen (aus drafted_cards)"""
        if card not in player.drafted_cards:
            return False
        
        # Verkaufsbelohnungen
        rewards = {
            Element.FIRE: [1, 1, 1],
            Element.EARTH: [1, 1, 1, 1],
            Element.AIR: [1, 3],
            Element.WATER: [3],
            Element.DRAGON: [6]
        }
        
        stones = rewards.get(card.element, [1])
        overflow = player.add_stones(stones)
        
        # Wenn overflow: Spieler muss waehlen welche Steine er behaelt
        if overflow:
            self._handle_stone_overflow(player, overflow)
        
        player.drafted_cards.remove(card)
        self.discard.append(card)
        
        return True
    
    def _handle_stone_overflow(self, player: Player, overflow: List[int]):
        """
        Interaktive Auswahl wenn zu viele Steine
        Spieler waehlt welche Steine er aus ALLEN (inkl. overflow) abwerfen will
        """
        print(f"\n Du hast zu viele Steine! ({len(overflow)} Stein(e) zu viel)")
        print(f"Waehle {len(overflow)} Stein(e) zum Abwerfen aus ALLEN Steinen:\n")
        
        # Erstelle temporÃ¤re Liste ALLER Steine (aktuelle + overflow)
        all_stones = []
        for stone in player.stones:
            if stone:
                all_stones.append(stone)
        
        # FÃ¼ge overflow hinzu
        for stone_type in overflow:
            from vale_game_final import Stone
            all_stones.append(Stone(base_type=stone_type))
        
        # Zeige ALLE Steine
        for i, stone in enumerate(all_stones):
            value = player.stone_values[stone.base_type]
            print(f"  [{i}] Stein mit Basis {stone.base_type} (Wert: {value})")
        
        # Hole Input
        discard_cmd = input(f"\nSteine abwerfen (z.B. '0 2' fuer {len(overflow)} Steine) > ")
        
        # EXIT check
        if discard_cmd.lower() == "exit":
            print("\nSpiel beendet.")
            exit(0)
        
        try:
            discard_indices = [int(x) for x in discard_cmd.split()]
            
            if len(discard_indices) != len(overflow):
                print(f" Fehler: Du musst genau {len(overflow)} Stein(e) abwerfen!")
                return self._handle_stone_overflow(player, overflow)
            
            # Validiere Indices
            for idx in discard_indices:
                if idx < 0 or idx >= len(all_stones):
                    print(f" Fehler: Ungueltiger Index {idx}!")
                    return self._handle_stone_overflow(player, overflow)
            
            # Behalte nur die NICHT abgeworfenen Steine
            kept_stones = [stone for i, stone in enumerate(all_stones) if i not in discard_indices]
            
            # Setze player.stones neu (fÃ¼lle bis max_stone_slots)
            player.stones = [None] * player.max_stone_slots
            for i, stone in enumerate(kept_stones):
                if i < player.max_stone_slots:
                    player.stones[i] = stone
            
            print(f"\n {len(overflow)} Stein(e) abgeworfen!")
            
        except (ValueError, IndexError):
            print(" Fehler: Ungueltige Eingabe!")
            return self._handle_stone_overflow(player, overflow)
    
    def tame_card(self, player: Player, card: CardData) -> bool:
        """Zhme Karte (drafted_cards  hand)"""
        if card not in player.drafted_cards:
            return False
        
        player.drafted_cards.remove(card)
        player.hand.append(card)
        

        # EVENT: on_tame triggern (fr Triton)
        self.trigger_event("on_tame", {
            "player": player,
            "card": card
        })

        return True
    
    def summon_card(self, player: Player, card: CardData, stone_indices: List[int]) -> bool:
        """
        Beschwre Karte
        stone_indices: Liste der Slot-Indizes die ausgegeben werden sollen
        """
        if card not in player.hand:
            return False
        
        if len(player.tableau) >= player.max_tableau_size:
            return False
        
        # Berechne tatsächliche Kosten (mit Modifiern)
        actual_cost = player.get_card_cost(card)
        
        # Prfe ob ausgewhlte Steine ausreichen
        total = sum(player.stone_values[player.stones[i].base_type] for i in stone_indices 
                   if 0 <= i < len(player.stones) and player.stones[i] is not None)
        
        if total < actual_cost:
            return False
        
        # NEU: Prfe ob IMMEDIATE-Effekt ausfhrbar ist
        if card.has_timing(EffectTiming.IMMEDIATE):
            if not card.can_execute_effect(self, player, EffectTiming.IMMEDIATE):
                return False  # Effekt nicht ausfhrbar  Beschwrung blockiert!
        
        # Bezahlen (kein Rckgeld!)

        # Tracke die base_types der bezahlten Steine (fr Event-System)
        paid_stones = [player.stones[idx].base_type for idx in stone_indices 
                      if 0 <= idx < len(player.stones) and player.stones[idx] is not None]

        player.spend_stones(stone_indices)
        
        # Karte in Auslage
        player.hand.remove(card)
        player.tableau.append(card)
        
        # PERSISTENT Effekt ausfÃ¼hren (expand_stone_slots etc.)
        if card.has_timing(EffectTiming.PERSISTENT):
            # Zuerst Effekt ausfÃ¼hren (z.B. expand_stone_slots)
            self.execute_card_effect(card, player, EffectTiming.PERSISTENT)
            # Dann Stone-Modifiers neu berechnen
            player.apply_stone_modifiers()
        
        # IMMEDIATE Effekt ausfhren
        if card.has_timing(EffectTiming.IMMEDIATE):
            self.execute_card_effect(card, player, EffectTiming.IMMEDIATE)
        

        # EVENT: on_summon triggern (fr Phoenix, Sylphe, Kappa, Wasserspeier)
        self.trigger_event("on_summon", {
            "player": player,
            "card": card,
            "paid_stones": paid_stones
        })

        return True
    
    def free_card(self, player: Player, card: CardData, stone_indices: List[int]) -> bool:
        """
        Entferne Karte aus eigener Auslage (um Platz zu schaffen)
        Kosten = aktuelle Runde
        Karte geht auf Ablagestapel
        """
        if card not in player.tableau:
            return False
        
        cost = self.current_round
        
        # Prfe ob Steine ausreichen
        total = sum(player.stone_values[player.stones[i].base_type] for i in stone_indices 
                   if 0 <= i < len(player.stones) and player.stones[i] is not None)
        
        if total < cost:
            return False
        
        # Bezahlen
        player.spend_stones(stone_indices)
        
        # Merke ob Karte PERSISTENT war
        was_persistent = card.has_timing(EffectTiming.PERSISTENT)
        
        # Entferne aus Auslage
        player.tableau.remove(card)
        self.discard.append(card)
        
        # PERSISTENT Effekt: Stone-Modifiers neu berechnen
        if was_persistent:
            player.apply_stone_modifiers()
        
        return True
    
    def start_activation_phase(self):
        """Starte Aktivierungsphase"""
        self.phase = "activation"
        
        for player in self.players:
            for card in player.tableau:
                if card.has_timing(EffectTiming.ACTIVATION):
                    # Prfe ob Effekt ausfhrbar ist
                    if card.can_execute_effect(self, player, EffectTiming.ACTIVATION):
                        # Fhre Effekt aus
                        self.execute_card_effect(card, player, EffectTiming.ACTIVATION)
                    # Wenn nicht ausfhrbar  wird bersprungen
    
    def check_win_condition(self) -> Optional[Player]:
        """Prfe Siegbedingung"""
        # 60 VP?
        for player in self.players:
            if player.victory_points >= 60:
                return player
        
        # Runde 10 vorbei?
        if self.current_round > self.max_rounds:
            return max(self.players, key=lambda p: p.victory_points)
        
        return None
    
    def next_round(self):
        """Naechste Runde"""
        self.current_round += 1
        
        # Erweitere Tableau
        for player in self.players:
            player.max_tableau_size = self.current_round


# ===== UNDO-SYSTEM =====

@dataclass
class GameStateSnapshot:
    """
    Snapshot des kompletten Game-States fr Undo
    Speichert ALLES was sich ndern kann
    """
    # Game-State
    phase: str
    current_round: int
    
    # Karten (Deep Copies!)
    deck: List[CardData]
    market: List[CardData]
    discard: List[CardData]
    
    # Draft-State
    draft_order: List[int]
    draft_position: int
    draft_selections: Dict[int, List[CardData]]
    
    # Player-States (Deep Copies!)
    player_states: List[Dict[str, Any]]
    
    # Pending Decision (falls vorhanden)
    pending_decision: Optional[Decision]
    decision_callback: Optional[Callable]

class UndoManager:
    """
    Verwaltet Undo-Stack fr das Spiel
    """
    def __init__(self):
        self.snapshots: List[GameStateSnapshot] = []
        self.max_snapshots = 50  # Begrenze Stack-Gre
    
    def can_undo(self) -> bool:
        """Gibt es Snapshots zum Rckgngig machen?"""
        return len(self.snapshots) > 0
    
    def save_snapshot(self, game: ValeGame):
        """
        Speichere aktuellen Game-State
        """
        # Player-States serialisieren
        player_states = []
        for player in game.players:
            state = {
                'name': player.name,
                'id': player.id,
                'drafted_cards': copy.deepcopy(player.drafted_cards),
                'hand': copy.deepcopy(player.hand),
                'tableau': copy.deepcopy(player.tableau),
                'stones': copy.deepcopy(player.stones),
                'max_stone_slots': player.max_stone_slots,
                'stone_values': copy.deepcopy(player.stone_values),
                'victory_points': player.victory_points,
                'max_tableau_size': player.max_tableau_size
            }
            player_states.append(state)
        
        # Snapshot erstellen
        snapshot = GameStateSnapshot(
            phase=game.phase,
            current_round=game.current_round,
            deck=copy.deepcopy(game.deck),
            market=copy.deepcopy(game.market),
            discard=copy.deepcopy(game.discard),
            draft_order=copy.deepcopy(game.draft_order),
            draft_position=game.draft_position,
            draft_selections=copy.deepcopy(game.draft_selections),
            player_states=player_states,
            pending_decision=game.pending_decision,  # Nicht kopieren (zu komplex)
            decision_callback=game.decision_callback
        )
        
        # Zum Stack hinzufgen
        self.snapshots.append(snapshot)
        
        # Stack-Gre begrenzen
        if len(self.snapshots) > self.max_snapshots:
            self.snapshots.pop(0)
    
    def restore_snapshot(self, game: ValeGame) -> bool:
        """
        Stelle letzten Snapshot wieder her
        Returns: True wenn erfolgreich, False wenn kein Snapshot vorhanden
        """
        if not self.can_undo():
            return False
        
        # Letzten Snapshot holen
        snapshot = self.snapshots.pop()
        
        # Game-State wiederherstellen
        game.phase = snapshot.phase
        game.current_round = snapshot.current_round
        game.deck = copy.deepcopy(snapshot.deck)
        game.market = copy.deepcopy(snapshot.market)
        game.discard = copy.deepcopy(snapshot.discard)
        game.draft_order = copy.deepcopy(snapshot.draft_order)
        game.draft_position = snapshot.draft_position
        game.draft_selections = copy.deepcopy(snapshot.draft_selections)
        game.pending_decision = snapshot.pending_decision
        game.decision_callback = snapshot.decision_callback
        
        # Player-States wiederherstellen
        for i, player_state in enumerate(snapshot.player_states):
            player = game.players[i]
            player.drafted_cards = copy.deepcopy(player_state['drafted_cards'])
            player.hand = copy.deepcopy(player_state['hand'])
            player.tableau = copy.deepcopy(player_state['tableau'])
            player.stones = copy.deepcopy(player_state['stones'])
            player.max_stone_slots = player_state['max_stone_slots']
            player.stone_values = copy.deepcopy(player_state['stone_values'])
            player.victory_points = player_state['victory_points']
            player.max_tableau_size = player_state['max_tableau_size']
        
        return True
    
    def clear(self):
        """Lsche alle Snapshots"""
        self.snapshots = []
    
    def get_undo_count(self) -> int:
        """Wie viele Undo-Schritte sind verfgbar?"""
        return len(self.snapshots)


# Globaler Undo-Manager (wird in interaktiven Funktionen verwendet)
undo_manager = UndoManager()


# ===== INTERAKTIVE MENS =====

def get_user_input(prompt: str = "> ") -> str:
    """Hole User-Input (mit Fehlerbehandlung und EXIT-Support)"""
    try:
        user_input = input(prompt).strip().lower()
        
        # EXIT Ã¼berall mÃ¶glich
        if user_input == "exit":
            print("\nSpiel beendet.")
            exit(0)
        
        return user_input
    except (EOFError, KeyboardInterrupt):
        return "quit"

def handle_pending_decision(game: ValeGame, player: Player):
    """
    Zeige und handle ausstehende Entscheidung
    Returns: True wenn erfolgreich, False bei Fehler
    """
    if not game.has_pending_decision():
        return True
    
    decision = game.pending_decision
    
    # Zeige Prompt
    print(f"\n>>> {decision.prompt}")
    print()
    
    # Zeige Optionen
    for i, option in enumerate(decision.options, 1):
        if isinstance(option, dict) and "name" in option:
            print(f"[{i}] {option['name']}")
        elif hasattr(option, 'name'):
            print(f"[{i}] {option.name}")
        else:
            print(f"[{i}] {str(option)}")
    
    print()
    
    # Hole Input
    max_choices = decision.max_choices
    if max_choices > 1:
        prompt_text = f"Waehle {decision.min_choices}-{max_choices} Option(en) (z.B. '1 3') > "
    else:
        prompt_text = "Waehle 1 Option > "
    
    choice_cmd = get_user_input(prompt_text)
    
    try:
        # Parse Choices
        if max_choices > 1:
            choices = [int(x)-1 for x in choice_cmd.split()]
        else:
            choices = [int(choice_cmd)-1]
        
        # Validiere
        if len(choices) < decision.min_choices or len(choices) > decision.max_choices:
            print(f"\n Fehler: Du musst {decision.min_choices}-{decision.max_choices} Option(en) waehlen!")
            return handle_pending_decision(game, player)  # Retry
        
        # Validiere Indices
        for idx in choices:
            if idx < 0 or idx >= len(decision.options):
                print(f"\n Fehler: Ungueltiger Index {idx+1}!")
                return handle_pending_decision(game, player)  # Retry
        
        # LÃ¶se Decision auf
        success = game.resolve_decision(choices)
        if success:
            # Check ob weitere Decision pending (z.B. Hydra 2. Wahl)
            if game.has_pending_decision():
                return handle_pending_decision(game, player)
            return True
        else:
            print("\n Fehler beim Ausfuehren!")
            return False
    
    except (ValueError, IndexError) as e:
        print(f"\n Ungueltige Eingabe!")
        return handle_pending_decision(game, player)  # Retry

def interactive_draft_phase(game: ValeGame):
    """
    Interaktive Draft-Phase
    Spieler whlen abwechselnd Karten aus dem Market
    """
    while game.phase == "draft":
        current_player = game.get_current_draft_player()
        if not current_player or not game.market:
            break
        
        # Display
        display_header(game.current_round)
        display_all_players(game, current_player.id)
        display_discard_summary(game)
        display_phase_header("Draft-Phase")
        
        print(f"\n{current_player.name} ist dran! Whle 1 Karte:\n")
        
        # Zeige verfuegbare Karten
        for i, card in enumerate(game.market, 1):
            element = format_element(card.element)
            print(f"[{i}] {card.name} ({element}, Kosten: {card.cost})")
            if card.notes:
                print(f"    {card.notes}")
            print()
        
        display_separator("-")
        print(f"Befehle: [1-{len(game.market)}] Karte waehlen | [u] Rueckgaengig | [?] Hilfe")
        
        # Input
        cmd = get_user_input()
        
        if cmd == "quit" or cmd == "q":
            print("\nSpiel beendet.")
            return False
        
        elif cmd == "u" or cmd == "rueckgaengig":
            if undo_manager.restore_snapshot(game):
                print("\n Zug rueckgaengig gemacht!")
                input("\nWeiter mit ENTER...")
            else:
                print("\n Kein Undo verfuegbar!")
                input("\nWeiter mit ENTER...")
        
        elif cmd == "?" or cmd == "hilfe":
            print("\nHILFE:")
            print(f"  [1-{len(game.market)}] - Karte aus dem Market waehlen")
            print("  [u] - Letzten Zug rueckgaengig machen")
            print("  [?] - Diese Hilfe anzeigen")
            input("\nWeiter mit ENTER...")
        
        else:
            # Versuche Kartennummer zu parsen
            try:
                card_num = int(cmd)
                if 1 <= card_num <= len(game.market):
                    # Snapshot VOR der Aktion
                    undo_manager.save_snapshot(game)
                    
                    # Fuehre Draft-Pick aus
                    card = game.market[card_num - 1]
                    success = game.draft_pick(card)
                    
                    if success:
                        print(f"\n {current_player.name} whlt {card.name}")
                        input("\nWeiter mit ENTER...")
                    else:
                        print("\n Fehler beim Draft-Pick!")
                        input("\nWeiter mit ENTER...")
                else:
                    print(f"\n Ungltige Nummer! Whle 1-{len(game.market)}")
                    input("\nWeiter mit ENTER...")
            except ValueError:
                print(f"\n Ungltige Eingabe: {cmd}")
                input("\nWeiter mit ENTER...")
    
    return True

def interactive_action_phase(game: ValeGame, player: Player):
    """
    Interaktive Action-Phase fr einen Spieler
    SELL, TAME, SUMMON, FREE in beliebiger Reihenfolge
    """
    # Berechne Modifiers zu Beginn der Phase (wichtig für cost_modifier!)
    player.apply_stone_modifiers()
    
    while True:
        # Display
        display_header(game.current_round)
        display_all_players(game, player.id)
        display_discard_summary(game)
        display_phase_header("Action-Phase")
        
        print(f"\n{player.name} ist dran!\n")
        
        # Zeige Optionen
        display_drafted_cards(player)
        display_hand(player)
        display_tableau_summary(player)
        display_stones_and_vp(player)
        
        display_separator("-")
        
        # GrÃ¼ne FÃ¤rbung fÃ¼r verfÃ¼gbare Befehle
        GREEN = "\033[92m"
        RESET = "\033[0m"
        
        # PrÃ¼fe was mÃ¶glich ist
        commands = []
        
        if player.drafted_cards:
            commands.append(f"{GREEN}[v] Verkaufen{RESET}")
            commands.append(f"{GREEN}[z] Zaehmen{RESET}")
        else:
            commands.append("[v] Verkaufen")
            commands.append("[z] Zaehmen")
        
        if player.hand and len(player.tableau) < player.max_tableau_size and player.get_stone_value() >= 0:
            commands.append(f"{GREEN}[b] Beschwoeren{RESET}")
        else:
            commands.append("[b] Beschwoeren")
        
        if player.tableau:
            commands.append(f"{GREEN}[f] Freilassen{RESET}")
        else:
            commands.append("[f] Freilassen")
        
        # Immer verfÃ¼gbar
        commands.append("[t] Tableau")
        commands.append("[a] Ablagestapel")
        commands.append(f"{GREEN}[u] Rueckgaengig{RESET}")
        
        if not player.drafted_cards:
            commands.append(f"{GREEN}[x] Zug beenden{RESET}")
        else:
            commands.append("[x] Zug beenden")
        
        print("Befehle:")
        print("  " + "  | ".join(commands[:4]))
        print("  " + "  | ".join(commands[4:]))
        
        # Input
        cmd = get_user_input()
        
        if cmd == "quit" or cmd == "q":
            return False
        
        elif cmd == "x" or cmd == "weiter":
            # Pruefe ob alle drafted_cards verarbeitet wurden
            if player.drafted_cards:
                print("\n Du musst alle drafted cards verkaufen oder zaehmen!")
                print(f"   Noch {len(player.drafted_cards)} Karte(n) im Draft.")
                input("\nWeiter mit ENTER...")
                continue
            
            print("\n Zug beendet!")
            input("\nWeiter mit ENTER...")
            break
        
        elif cmd == "u" or cmd == "rueckgaengig":
            if undo_manager.restore_snapshot(game):
                print("\n Zug rueckgaengig gemacht!")
                input("\nWeiter mit ENTER...")
            else:
                print("\n Kein Undo verfuegbar!")
                input("\nWeiter mit ENTER...")
        
        elif cmd == "v" or cmd == "verkaufen":
            # VERKAUFEN: drafted_cards  discard (+Steine)
            if not player.drafted_cards:
                print("\n Keine drafted cards zum Verkaufen!")
                input("\nWeiter mit ENTER...")
                continue
            
            print("\nWelche Karte verkaufen?")
            for i, card in enumerate(player.drafted_cards, 1):
                print(f"[{i}] {card.name}")
            
            sell_cmd = get_user_input("Karte > ")
            try:
                card_num = int(sell_cmd)
                if 1 <= card_num <= len(player.drafted_cards):
                    # Snapshot VOR der Aktion
                    undo_manager.save_snapshot(game)
                    
                    card = player.drafted_cards[card_num - 1]
                    success = game.sell_card(player, card)
                    
                    if success:
                        print(f"\n {card.name} verkauft!")
                        input("\nWeiter mit ENTER...")
                    else:
                        print("\n Verkauf fehlgeschlagen!")
                        input("\nWeiter mit ENTER...")
                else:
                    print(f"\n Ungueltige Nummer!")
                    input("\nWeiter mit ENTER...")
            except ValueError:
                print(f"\n Ungueltige Eingabe!")
                input("\nWeiter mit ENTER...")
        
        elif cmd == "z" or cmd == "zaehmen":
            # TAME: drafted_cards  hand
            # ZAEHMEN: drafted_cards  hand
            if not player.drafted_cards:
                print("\n Keine drafted cards zum Zaehmen!")
                input("\nWeiter mit ENTER...")
                continue
            
            print("\nWelche Karte zaehmen?")
            for i, card in enumerate(player.drafted_cards, 1):
                print(f"[{i}] {card.name}")
            
            tame_cmd = get_user_input("Karte > ")
            try:
                card_num = int(tame_cmd)
                if 1 <= card_num <= len(player.drafted_cards):
                    # Snapshot VOR der Aktion
                    undo_manager.save_snapshot(game)
                    
                    card = player.drafted_cards[card_num - 1]
                    success = game.tame_card(player, card)
                    
                    if success:
                        print(f"\n {card.name} gezaehmt!")
                        input("\nWeiter mit ENTER...")
                    else:
                        print("\n Zaehmen fehlgeschlagen!")
                        input("\nWeiter mit ENTER...")
                else:
                    print(f"\n Ungueltige Nummer!")
                    input("\nWeiter mit ENTER...")
            except ValueError:
                print(f"\n Ungueltige Eingabe!")
                input("\nWeiter mit ENTER...")
        
        elif cmd == "b" or cmd == "beschwoeren":
            # BESCHWOEREN: hand  tableau (bezahle mit Steinen)
            if not player.hand:
                print("\n Keine Karten auf der Hand!")
                input("\nWeiter mit ENTER...")
                continue
            
            # Pruefe ob Tableau voll ist
            if len(player.tableau) >= player.max_tableau_size:
                print(f"\n Tableau ist voll! ({player.max_tableau_size}/{player.max_tableau_size})")
                print("Tipp: Benutze [f] Freilassen um Platz zu schaffen.")
                input("\nWeiter mit ENTER...")
                continue
            
            print("\nWelche Karte beschwoeren?")
            for i, card in enumerate(player.hand, 1):
                print(f"[{i}] {card.name} (Kosten: {card.cost})")
            
            summon_cmd = get_user_input("Karte > ")
            
            # Parse number (1, 2, 3, ...)
            try:
                card_num = int(summon_cmd)
                if 1 <= card_num <= len(player.hand):
                    card = player.hand[card_num - 1]
                    
                    # Snapshot VOR der Aktion
                    undo_manager.save_snapshot(game)
                    
                    # Berechne tatsächliche Kosten
                    actual_cost = player.get_card_cost(card)
                    
                    # SPECIAL CASE: Tatsächliche Kosten == 0
                    if actual_cost == 0:
                        # Frage nur ob beschwÃ¶ren
                        confirm = get_user_input(f"Beschwoere {card.name} kostenlos? (y/n) > ")
                        if confirm == "y" or confirm == "yes" or confirm == "j" or confirm == "ja":
                            success = game.summon_card(player, card, [])
                            
                            if success:
                                print(f"\n {card.name} beschworen!")
                                
                                # Check ob Decision pending
                                if game.has_pending_decision():
                                    handle_pending_decision(game, player)
                                
                                input("\nWeiter mit ENTER...")
                            else:
                                print("\n Beschwoerung fehlgeschlagen!")
                                input("\nWeiter mit ENTER...")
                        else:
                            print("\n BeschwÃ¶rung abgebrochen!")
                            input("\nWeiter mit ENTER...")
                        continue
                    
                    # Kann der Spieler bezahlen?
                    actual_cost = player.get_card_cost(card)
                    total = player.get_stone_value()
                    if total < actual_cost:
                        print(f"\n Nicht genug Steine! Benoetigt: {actual_cost}, Verfuegbar: {total}")
                        input("\nWeiter mit ENTER...")
                        continue
                    
                    # Waehle Steine
                    cost_display = f"{card.cost}"
                    if player.cost_modifier != 0:
                        cost_display = f"{card.cost} → {actual_cost}"
                    
                    print(f"\nBeschwoere {card.name} (Kosten: {cost_display})")
                    print("Waehle Steine (z.B. '0 1' fuer die ersten zwei Steine):")
                    
                    for i, stone in enumerate(player.stones):
                        if stone:
                            value = player.stone_values[stone.base_type]
                            print(f"  [{i}] Stein mit Basis {stone.base_type} (Wert: {value})")
                    
                    stones_cmd = get_user_input("Steine > ")
                    try:
                        stone_indices = [int(x) for x in stones_cmd.split()]
                        
                        # Pruefe ob genug Wert
                        paid_value = sum(player.stone_values[player.stones[i].base_type] 
                                       for i in stone_indices 
                                       if i < len(player.stones) and player.stones[i])
                        
                        if paid_value >= actual_cost:
                            # Snapshot VOR der Aktion
                            undo_manager.save_snapshot(game)
                            
                            success = game.summon_card(player, card, stone_indices)
                            
                            if success:
                                print(f"\n {card.name} beschworen!")
                                
                                # Check ob Decision pending (z.B. Hydra)
                                if game.has_pending_decision():
                                    handle_pending_decision(game, player)
                                
                                input("\nWeiter mit ENTER...")
                            else:
                                print("\n Beschwoerung fehlgeschlagen!")
                                input("\nWeiter mit ENTER...")
                        else:
                            print(f"\n Nicht genug Wert! Benoetigt: {actual_cost}, Bezahlt: {paid_value}")
                            input("\nWeiter mit ENTER...")
                    
                    except (ValueError, IndexError):
                        print(f"\n Ungueltige Stein-Auswahl!")
                        input("\nWeiter mit ENTER...")
                else:
                    print(f"\n Ungueltige Karte!")
                    input("\nWeiter mit ENTER...")
            except ValueError:
                print(f"\n Ungueltige Eingabe!")
                input("\nWeiter mit ENTER...")
        
        elif cmd == "f" or cmd == "freilassen":
            # FREILASSEN: tableau  discard (-Steine)
            if not player.tableau:
                print("\n Kein Tableau zum Freilassen!")
                input("\nWeiter mit ENTER...")
                continue
            
            print("\nWelche Kreatur freilassen?")
            for i, card in enumerate(player.tableau, 1):
                print(f"[{i}] {card.name}")
            
            free_cmd = get_user_input("Karte > ")
            try:
                card_num = int(free_cmd)
                if 1 <= card_num <= len(player.tableau):
                    # Snapshot VOR der Aktion
                    undo_manager.save_snapshot(game)
                    
                    card = player.tableau[card_num - 1]
                    success = game.free_card(player, card, [])  # TODO: Stone selection
                    
                    if success:
                        print(f"\n {card.name} freigelassen!")
                        input("\nWeiter mit ENTER...")
                    else:
                        print("\n Freilassen fehlgeschlagen!")
                        input("\nWeiter mit ENTER...")
                else:
                    print(f"\n Ungueltige Nummer!")
                    input("\nWeiter mit ENTER...")
            except ValueError:
                print(f"\n Ungueltige Eingabe!")
                input("\nWeiter mit ENTER...")
        
        elif cmd == "t" or cmd == "tableau":
            # Zeige Tableau-Auswahl
            print("\nWelches Tableau anzeigen?")
            for i, p in enumerate(game.players, 1):
                marker = " (DU)" if p.id == player.id else ""
                print(f"[{i}] {p.name}{marker}")
            
            tableau_cmd = get_user_input("Spieler > ")
            try:
                player_num = int(tableau_cmd)
                if 1 <= player_num <= len(game.players):
                    display_tableau_detail_view(game.players[player_num - 1])
                    input("\nWeiter mit ENTER...")
                else:
                    print(f"\n Ungueltiger Spieler!")
                    input("\nWeiter mit ENTER...")
            except ValueError:
                print(f"\n Ungueltige Eingabe!")
                input("\nWeiter mit ENTER...")
        
        elif cmd == "a" or cmd == "ablage":
            # Zeige Ablagestapel Detail
            display_discard_detail_view(game)
            input("\nWeiter mit ENTER...")
        
        else:
            print(f"\n Ungueltige Eingabe: {cmd}")
            print("Tipp: [v] Verkaufen, [z] Zaehmen, [b] Beschwoeren, [f] Freilassen")
            print("      [t] Tableau, [a] Ablage, [u] Rueckgaengig, [x] Zug beenden")
            input("\nWeiter mit ENTER...")

    
    return True

def interactive_activation_phase(game: ValeGame):
    """
    Interaktive Activation-Phase
    Jeder Spieler aktiviert seine ACTIVATION-Effekte (Reihenfolge waehlbar)
    """
    game.phase = "activation"
    
    # Gehe durch jeden Spieler
    for player in game.players:
        # Tracke welche Karten bereits aktiviert wurden (über card.id)
        activated_card_ids = set()
        
        # Zeige Spieler-Turn
        while True:
            # Finde alle Karten mit ACTIVATION die noch nicht aktiviert wurden
            activation_cards = [c for c in player.tableau 
                               if c.has_timing(EffectTiming.ACTIVATION) and
                                  c.can_execute_effect(game, player, EffectTiming.ACTIVATION) and
                                  c.id not in activated_card_ids]  # ✅ Nicht schon aktiviert!
            
            if not activation_cards:
                break  # Keine aktivierbaren Karten mehr -> nächster Spieler
            
            display_header(game.current_round)
            display_all_players(game, player.id)
            display_phase_header("Activation-Phase")
            
            print(f"\n{player.name} ist dran!\n")
            print("ACTIVATION-Effekte im Tableau:")
            
            for i, card in enumerate(activation_cards, 1):
                element = format_element(card.element)
                print(f"[{i}] {card.name} ({element})")
                if card.notes:
                    print(f"    {card.notes}")
                print()
            
            display_separator("-")
            if len(activation_cards) == 1:
                print("Befehle: [1] Effekt aktivieren | [u] Rueckgaengig")
            else:
                print(f"Befehle: [1-{len(activation_cards)}] Effekt aktivieren | [u] Rueckgaengig")
            
            cmd = get_user_input()
            
            if cmd == "quit" or cmd == "q":
                return False
            
            elif cmd == "u" or cmd == "rueckgaengig":
                if undo_manager.restore_snapshot(game):
                    print("\n Zug rueckgaengig gemacht!")
                    input("\nWeiter mit ENTER...")
                    # Liste wird beim nächsten Loop neu gefiltert
                else:
                    print("\n Kein Undo verfuegbar!")
                    input("\nWeiter mit ENTER...")
            
            else:
                # Versuche Kartennummer zu parsen
                try:
                    card_num = int(cmd)
                    if 1 <= card_num <= len(activation_cards):
                        # Snapshot VOR der Aktion
                        undo_manager.save_snapshot(game)
                        
                        card = activation_cards[card_num - 1]
                        
                        # Fuehre Effekt aus (can_execute wurde schon geprüft)
                        game.execute_card_effect(card, player, EffectTiming.ACTIVATION)
                        
                        print(f"\n {card.name} aktiviert!")
                        
                        # Markiere als aktiviert (über card.id)
                        activated_card_ids.add(card.id)
                        
                        # Check ob Decision pending (z.B. Basilisk, Erhabener Djinn)
                        if game.has_pending_decision():
                            handle_pending_decision(game, player)
                        
                        input("\nWeiter mit ENTER...")
                        # Liste wird beim nächsten Loop neu gefiltert
                    else:
                        print(f"\n Ungueltige Nummer!")
                        input("\nWeiter mit ENTER...")
                except ValueError:
                    print(f"\n Ungueltige Eingabe: {cmd}")
                    input("\nWeiter mit ENTER...")
    
    # Alle Spieler fertig
    print("\n Activation-Phase abgeschlossen!")
    input("\nWeiter mit ENTER...")
    
    return True


# ===== DISPLAY-FUNKTIONEN FR INTERAKTIVES TERMINAL-SPIEL =====

def display_separator(char="", length=67):
    """Trennlinie"""
    print(char * length)

def display_header(round_num):
    """Hauptheader mit Rundenzahl"""
    display_separator("-")
    title = f"VALE OF ETERNITY - RUNDE {round_num}"
    padding = (67 - len(title)) // 2
    print(" " * padding + title)
    display_separator("-")
    print()

def display_phase_header(phase_name):
    """Phase-Header"""
    display_separator("-")
    title = phase_name.upper()
    padding = (67 - len(title)) // 2
    print(" " * padding + title)
    display_separator("-")
    print()

def format_stone_display(player):
    """Formatiere Steine fr Anzeige: [1]=1 [3]=3 [6]=6 [ ]"""
    parts = []
    for stone in player.stones:
        if stone:
            value = player.stone_values[stone.base_type]
            parts.append(f"[{stone.base_type}]={value}")
        else:
            parts.append("[ ]")
    return "  ".join(parts)

def format_element(element):
    """Formatiere Element-Namen (Deutsch)"""
    names = {
        Element.FIRE: "FEUER",
        Element.WATER: "WASSER",
        Element.EARTH: "ERDE",
        Element.AIR: "LUFT",
        Element.DRAGON: "DRACHE"
    }
    return names.get(element, element.value)

def format_timing(timing):
    """Formatiere Timing fr Anzeige"""
    if timing == EffectTiming.IMMEDIATE:
        return "IMMEDIATE"
    elif timing == EffectTiming.PERSISTENT:
        return "PERSISTENT"
    elif timing == EffectTiming.ACTIVATION:
        return "ACTIVATION"
    else:
        return str(timing)

def display_player_summary(player, is_active=False):
    """
    Kompakte Spieler-bersicht (eine Box)
    """
    marker = "(DU)" if is_active else ""
    name_line = f"SPIELER {player.id + 1}: {player.name} {marker}"
    
    stones_display = format_stone_display(player)
    hand_size = len(player.hand)
    tableau_size = f"{len(player.tableau)}/{player.max_tableau_size}"
    
    info_line = f"VP: {player.victory_points}  |  Steine: {stones_display}  |  Hand: {hand_size}"
    
    # Tableau-Namen (nur erste 3, dann ...)
    tableau_names = [c.name for c in player.tableau[:3]]
    if len(player.tableau) > 3:
        tableau_names.append("...")
    
    if tableau_names:
        tableau_line = f"Tableau ({tableau_size}): {', '.join(tableau_names)}"
    else:
        tableau_line = f"Tableau ({tableau_size}): (leer)"
    
    # Box
    box_width = 67
    print("+" + "-" * (box_width - 2) + "+")
    print(f"| {name_line:<{box_width - 4}} |")
    print(f"| {info_line:<{box_width - 4}} |")
    print(f"| {tableau_line:<{box_width - 4}} |")
    print("+" + "-" * (box_width - 2) + "+")
    print()

def display_all_players(game, active_player_id=-1):
    """Zeige alle Spieler"""
    for player in game.players:
        is_active = (player.id == active_player_id)
        display_player_summary(player, is_active)

def display_discard_summary(game):
    """Zeige Ablagestapel (Kurzversion)"""
    box_width = 67
    count = len(game.discard)
    
    # Letzte 5 Karten
    recent = [c.name for c in game.discard[-5:]]
    if len(game.discard) > 5:
        recent_text = ", ".join(recent[::-1]) + ", ..."
    else:
        recent_text = ", ".join(recent[::-1]) if recent else "(leer)"
    
    title = f"ABLAGESTAPEL ({count} Karten)"
    
    print("+" + "-" * (box_width - 2) + "+")
    print(f"| {title:<{box_width - 4}} |")
    print(f"| Letzte: {recent_text:<{box_width - 12}} |")
    print("+" + "-" * (box_width - 2) + "+")
    print()

def display_drafted_cards(player):
    """Zeige Drafted Cards (zum Verkaufen/Zhmen)"""
    if not player.drafted_cards:
        return
    
    box_width = 67
    print("+" + "-" * (box_width - 2) + "+")
    print(f"| {'DEINE DRAFTED CARDS':<{box_width - 4}} |")
    print("+" + "-" * (box_width - 2) + "+")
    
    for i, card in enumerate(player.drafted_cards, 1):
        element = format_element(card.element)
        line = f"[{i}] {card.name} ({element}, ${card.cost})"
        print(f"| {line:<{box_width - 4}} |")
    
    print("+" + "-" * (box_width - 2) + "+")
    print()

def display_hand(player):
    """Zeige Hand"""
    if not player.hand:
        return
    
    box_width = 67
    count = len(player.hand)
    
    print("+" + "-" * (box_width - 2) + "+")
    print(f"| {f'HAND ({count} Karten)':<{box_width - 4}} |")
    print("+" + "-" * (box_width - 2) + "+")
    
    for i, card in enumerate(player.hand, 1):
        element = format_element(card.element)
        line = f"[{i}] {card.name} ({element}, ${card.cost})"
        print(f"| {line:<{box_width - 4}} |")
    
    print("+" + "-" * (box_width - 2) + "+")
    print()


def display_tableau_summary(player):
    """Zeige Tableau (Kurzversion)"""
    box_width = 67
    count = len(player.tableau)
    max_count = player.max_tableau_size
    
    print("+" + "-" * (box_width - 2) + "+")
    print(f"| {f'TABLEAU ({count}/{max_count})':<{box_width - 4}} |")
    print("+" + "-" * (box_width - 2) + "+")
    
    if not player.tableau:
        print(f"| {'(leer)':<{box_width - 4}} |")
    else:
        for card in player.tableau:
            element = format_element(card.element)
            # Finde Timing(s)
            timings = []
            if card.has_timing(EffectTiming.IMMEDIATE):
                timings.append("IMMEDIATE")
            if card.has_timing(EffectTiming.PERSISTENT):
                timings.append("PERSISTENT")
            if card.has_timing(EffectTiming.ACTIVATION):
                timings.append("ACTIVATION")
            timing_str = ", ".join(timings)
            
            line = f" {card.name} ({element}, ${card.cost}) - {timing_str}"
            print(f"| {line:<{box_width - 4}} |")
    
    print("+" + "-" * (box_width - 2) + "+")
    print()

def display_stones_and_vp(player):
    """Zeige Steine und VP"""
    stones = format_stone_display(player)
    total = player.get_stone_value()
    vp = player.victory_points
    
    print(f"Steine: {stones}    (Gesamt: {total})")
    print(f"VP: {vp}")
    print()

def display_card_info(card):
    """
    Zeige detaillierte Karten-Info mit Effekt-Beschreibung
    """
    element = format_element(card.element)
    print(f"\n{card.name} ({element}, Kosten: {card.cost})")
    
    # Effekt-Text aus notes (falls vorhanden)
    if card.notes:
        print(f"    {card.notes}")
    
    # Oder effect_actions anzeigen
    if card.effect_actions:
        for action in card.effect_actions:
            print(f"    Action: {action}")
    
    print()

def display_tableau_detail_view(player):
    """
    Zeige komplettes Tableau eines Spielers mit allen Details
    """
    display_separator("-")
    title = f"TABLEAU VON {player.name.upper()} ({len(player.tableau)}/{player.max_tableau_size} Kreaturen)"
    padding = (67 - len(title)) // 2
    print(" " * padding + title)
    display_separator("-")
    print()
    
    if not player.tableau:
        print("(leer)")
    else:
        for i, card in enumerate(player.tableau, 1):
            display_card_info(card)
    
    display_separator("-")
    print("Befehle: [zurck] Zurck zum Hauptmen")
    print()

def display_discard_detail_view(game):
    """
    Zeige kompletten Ablagestapel mit allen Karten
    """
    display_separator("-")
    title = f"ABLAGESTAPEL ({len(game.discard)} Karten)"
    padding = (67 - len(title)) // 2
    print(" " * padding + title)
    display_separator("-")
    print()
    
    if not game.discard:
        print("(leer)")
    else:
        # Zeige neueste zuerst
        for i, card in enumerate(reversed(game.discard), 1):
            element = format_element(card.element)
            print(f"[{i}] {card.name} ({element}, ${card.cost})")
            if card.notes:
                print(f"    {card.notes}")
            print()
            
            # Nur erste 20 zeigen
            if i >= 20:
                remaining = len(game.discard) - 20
                if remaining > 0:
                    print(f"... und {remaining} weitere Karten")
                break
    
    display_separator("-")
    print("Befehle: [zurck] Zurck zum Hauptmen")
    print()


# ===== ZUSAeTZLICHE DISPLAY-FUNKTIONEN FUeR MAIN LOOP =====

def clear_screen():
    """Loesche Terminal (optional)"""
    import os
    os.system('clear' if os.name == 'posix' else 'cls')

def display_round_start(round_num):
    """Zeige Rundenstart"""
    print("\n" * 2)
    display_separator("-")
    title = f"RUNDE {round_num} BEGINNT!"
    padding = (67 - len(title)) // 2
    print(" " * padding + title)
    display_separator("-")
    input("\nDruecke ENTER um zu starten...")
    print()

def display_round_end(game):
    """Zeige Rundenende mit Zwischenstand"""
    display_separator("-")
    title = f"RUNDE {game.current_round} ABGESCHLOSSEN"
    padding = (67 - len(title)) // 2
    print(" " * padding + title)
    display_separator("-")
    print()
    
    print("ZWISCHENSTAND:")
    for player in sorted(game.players, key=lambda p: p.victory_points, reverse=True):
        # Sammle Stein-Typen
        stone_types = [str(s.base_type) for s in player.stones if s is not None]
        stones_str = ", ".join(stone_types) if stone_types else "(keine)"
        
        hand_count = len(player.hand)
        tableau_size = f"{len(player.tableau)}/{player.max_tableau_size}"
        
        print(f"  {player.name}:")
        print(f"    VP: {player.victory_points}  |  Tableau: {tableau_size}  |  Steine: {stones_str}  |  Hand: {hand_count}")
    print()

def display_game_end(game, winner):
    """Zeige Spielende mit Gewinner"""
    print("\n" * 2)
    display_separator("-")
    title = "SPIEL BEENDET!"
    padding = (67 - len(title)) // 2
    print(" " * padding + title)
    display_separator("-")
    print()
    
    if winner:
        print(f"| GEWINNER: {winner.name} mit {winner.victory_points} VP! |")
    else:
        print("Unentschieden!")
    
    print()
    print("ENDSTAND:")
    for player in sorted(game.players, key=lambda p: p.victory_points, reverse=True):
        tableau_summary = ", ".join([c.name for c in player.tableau[:3]])
        if len(player.tableau) > 3:
            tableau_summary += ", ..."
        
        print(f"\n{player.name}:")
        print(f"  VP: {player.victory_points}")
        print(f"  Kreaturen: {len(player.tableau)}")
        print(f"  Tableau: {tableau_summary if tableau_summary else '(leer)'}")
    
    display_separator("-")
    print()


# ===== MAIN LOOP - VOLLSTAeNDIGES SPIEL =====

def play_game(player_names):
    """
    Spiele eine komplette Partie Vale of Eternity
    Returns: Winner (Player) oder None bei Quit
    """
    # Spiel erstellen
    game = ValeGame(player_names)
    global undo_manager
    undo_manager = UndoManager()  # Reset Undo-Manager
    
    print("\n VALE OF ETERNITY \n")
    print(f"Spieler: {', '.join(player_names)}")
    print("Ziel: 60 VP oder hoechste VP nach 10 Runden")
    input("\nDruecke ENTER um zu starten...")
    
    # Spielschleife: 10 Runden
    for round_num in range(1, 11):
        game.current_round = round_num
        
        # Rundenstart
        display_round_start(round_num)
        
        # Erweitere Tableau fuer alle Spieler
        for player in game.players:
            player.max_tableau_size = round_num
        
        # ===== DRAFT PHASE =====
        game.start_draft_phase()
        success = interactive_draft_phase(game)
        if not success:  # Quit
            return None
        
        # ===== ACTION PHASE =====
        # Reihenfolge basiert auf first_player_index (wie beim Draft)
        player_ids = list(range(len(game.players)))
        action_order = player_ids[game.first_player_index:] + player_ids[:game.first_player_index]
        
        for player_id in action_order:
            player = game.players[player_id]
            success = interactive_action_phase(game, player)
            if not success:  # Quit
                return None
        
        # ===== ACTIVATION PHASE =====
        success = interactive_activation_phase(game)
        if not success:  # Quit
            return None
        
        # Check Siegbedingung (60 VP?)
        winner = game.check_win_condition()
        if winner:
            display_game_end(game, winner)
            return winner
        
        # Rundenende
        display_round_end(game)
        input("Druecke ENTER fuer naechste Runde...")
    
    # Nach 10 Runden: Hoechste VP gewinnt
    winner = max(game.players, key=lambda p: p.victory_points)
    display_game_end(game, winner)
    return winner


if __name__ == "__main__":
    # Willkommenstext
    print("\n" * 3)
    display_separator("-")
    title = "VALE OF ETERNITY"
    subtitle = "Terminal Edition"
    padding1 = (67 - len(title)) // 2
    padding2 = (67 - len(subtitle)) // 2
    print(" " * padding1 + title)
    print(" " * padding2 + subtitle)
    display_separator("-")
    print()
    
    # Spieler-Namen eingeben
    print("Gib die Namen der Spieler ein (2-4 Spieler):")
    print("(Oder druecke ENTER fuer Standard: Alice, Bob)")
    print()
    
    player_input = input("Namen (komma-getrennt) > ").strip()
    
    if player_input:
        player_names = [name.strip() for name in player_input.split(",")]
        player_names = [name for name in player_names if name]  # Leere entfernen
        
        if len(player_names) < 2:
            print("\n Mindestens 2 Spieler benoetigt! Verwende Standard: Alice, Bob")
            player_names = ["Alice", "Bob"]
        elif len(player_names) > 4:
            print("\n Maximal 4 Spieler! Verwende erste 4 Namen")
            player_names = player_names[:4]
    else:
        player_names = ["Alice", "Bob"]
    
    print(f"\n[OK] Spieler: {', '.join(player_names)}")
    input("\nDruecke ENTER um zu starten...")
    
    # Spiel starten
    winner = play_game(player_names)
    
    if winner:
        print(f"\n Glueckwunsch {winner.name}! ")
    else:
        print("\n Bis zum naechsten Mal!")
    
    print()
