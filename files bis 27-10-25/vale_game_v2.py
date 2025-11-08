"""
Vale of Eternity - Game Engine V2
Mit Grundfunktionen und Action-Interpreter

Stand: 2025-10-24
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Dict, Any
import random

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

# ===== ENTSCHEIDUNGS-SYSTEM =====
@dataclass
class Decision:
    """Repräsentiert eine Entscheidung die ein Spieler treffen muss"""
    decision_type: str
    prompt: str
    options: List[Any]
    min_choices: int = 1
    max_choices: int = 1
    player_id: int = 0
    context: Dict[str, Any] = field(default_factory=dict)

# ===== KARTE =====
@dataclass
class Card:
    """Eine Spielkarte"""
    id: str
    name: str
    element: Element
    cost: int
    timings: List[EffectTiming]
    
    # NEU: Action-basierte Effekte
    effect_actions: List[Dict[str, Any]] = field(default_factory=list)
    
    # Für komplexe Karten
    effect_function: Optional[Callable] = None
    can_execute_function: Optional[Callable] = None
    
    # Metadaten
    family: str = ""
    notes: str = ""
    
    def __repr__(self):
        return f"{self.name} ({self.element.value}, ${self.cost})"
    
    def has_timing(self, timing: EffectTiming) -> bool:
        """Prüft ob Karte ein bestimmtes Timing hat"""
        return timing in self.timings
    
    def has_simple_effect(self) -> bool:
        """Ist der Effekt automatisch ausführbar?"""
        return len(self.effect_actions) > 0 and self.effect_function is None
    
    def can_execute_effect(self, game, player, timing: EffectTiming) -> bool:
        """Prüft ob Effekt mit diesem Timing ausführbar ist"""
        if not self.has_timing(timing):
            return True
        
        if not self.can_execute_function:
            return True
        
        return self.can_execute_function(game, player, timing)

# ===== RUNENSTEIN =====
@dataclass
class Stone:
    """Ein Runenstein mit Typ und Wert"""
    base_type: int  # 1, 3 oder 6
    value: int  # Aktueller Wert

# ===== SPIELER =====
@dataclass
class Player:
    """Ein Spieler"""
    name: str
    id: int
    
    hand: List[Card] = field(default_factory=list)
    tableau: List[Card] = field(default_factory=list)
    
    stones: List[Optional[Stone]] = field(default_factory=lambda: [None, None, None, None])
    max_stone_slots: int = 4
    
    stone_modifiers: Dict[int, int] = field(default_factory=dict)
    
    victory_points: int = 0
    max_tableau_size: int = 1
    
    def get_stone_value(self) -> int:
        """Gesamtwert aller Steine"""
        return sum(s.value for s in self.stones if s is not None)
    
    def can_afford(self, cost: int) -> bool:
        """Kann Spieler sich etwas leisten?"""
        return self.get_stone_value() >= cost
    
    def add_stones(self, stone_types: List[int]) -> List[int]:
        """Füge Steine hinzu (wendet aktuelle Modifikatoren an)"""
        overflow = []
        for stone_type in stone_types:
            base_value = stone_type
            modifier = self.stone_modifiers.get(stone_type, 0)
            actual_value = base_value + modifier
            
            placed = False
            for i in range(len(self.stones)):
                if self.stones[i] is None:
                    self.stones[i] = Stone(base_type=stone_type, value=actual_value)
                    placed = True
                    break
            
            if not placed:
                overflow.append(stone_type)
        
        return overflow
    
    def replace_stone(self, slot_index: int, stone_type: int):
        """Ersetze einen Stein in einem bestimmten Slot"""
        if 0 <= slot_index < len(self.stones):
            modifier = self.stone_modifiers.get(stone_type, 0)
            self.stones[slot_index] = Stone(base_type=stone_type, value=stone_type + modifier)
    
    def spend_stones(self, stone_indices: List[int]) -> int:
        """Gib ausgewählte Steine aus"""
        total = 0
        for idx in stone_indices:
            if 0 <= idx < len(self.stones) and self.stones[idx] is not None:
                total += self.stones[idx].value
                self.stones[idx] = None
        return total
    
    def get_stones_info(self) -> List[Optional[tuple]]:
        """Gibt Liste der Stein-Infos zurück"""
        return [(s.base_type, s.value) if s else None for s in self.stones]
    
    def expand_stone_slots(self, additional: int = 2):
        """Erweitere Stein-Slots"""
        for _ in range(additional):
            self.stones.append(None)
        self.max_stone_slots += additional
    
    def __repr__(self):
        return f"{self.name} (VP: {self.victory_points}, Stones: {self.get_stone_value()})"

# ===== SPIEL =====
class ValeGame:
    """Das Hauptspiel mit Action-Interpreter"""
    
    def __init__(self, player_names: List[str]):
        self.players = [Player(name, i) for i, name in enumerate(player_names)]
        self.current_round = 1
        self.max_rounds = 10
        
        self.deck: List[Card] = []
        self.market: List[Card] = []
        self.discard: List[Card] = []
        
        self.phase = "draft"
        
        self.draft_order: List[int] = []
        self.draft_position: int = 0
        self.draft_selections: dict = {}
        
        self.pending_decision: Optional[Decision] = None
        self.decision_callback: Optional[Callable] = None
        
        # Context für Effekt-Ausführung
        self.current_card: Optional[Card] = None
    
    def has_pending_decision(self) -> bool:
        """Wartet das Spiel auf eine Entscheidung?"""
        return self.pending_decision is not None
    
    def resolve_decision(self, choices: List[Any]) -> bool:
        """Löse eine ausstehende Entscheidung auf"""
        if not self.pending_decision:
            return False
        
        decision = self.pending_decision
        
        if len(choices) < decision.min_choices or len(choices) > decision.max_choices:
            return False
        
        if self.decision_callback:
            self.decision_callback(choices)
        
        self.pending_decision = None
        self.decision_callback = None
        
        return True
    
    def request_decision(self, decision: Decision, callback: Callable):
        """Fordere eine Entscheidung an"""
        self.pending_decision = decision
        self.decision_callback = callback
    
    # ===== GRUNDFUNKTIONEN =====
    
    def add_stones(self, player: Player, stone_types: List[int]):
        """1. Füge Runensteine hinzu"""
        player.add_stones(stone_types)
    
    def add_vp(self, player: Player, amount: int):
        """2. Füge Victory Points hinzu"""
        player.victory_points += amount
    
    def add_vp_per_creature(self, player: Player, vp_per: int, filter_dict: Optional[Dict] = None):
        """3. VP basierend auf Kreaturen-Anzahl"""
        creatures = player.tableau
        
        if filter_dict:
            if "cost_lte" in filter_dict:
                creatures = [c for c in creatures if c.cost <= filter_dict["cost_lte"]]
            
            if "element" in filter_dict:
                element = filter_dict["element"]
                if isinstance(element, str):
                    element = Element[element.upper()]
                creatures = [c for c in creatures if c.element == element]
            
            if "location" in filter_dict:
                if filter_dict["location"] == "hand":
                    creatures = player.hand
                elif filter_dict["location"] == "tableau":
                    creatures = player.tableau
            
            if "has_timing" in filter_dict:
                timing_str = filter_dict["has_timing"]
                timing = EffectTiming[timing_str.upper()]
                creatures = [c for c in creatures if c.has_timing(timing)]
        
        count = len(creatures)
        player.victory_points += count * vp_per
    
    def add_vp_per_element(self, player: Player, vp_per: int):
        """4. VP basierend auf verschiedenen Elementen"""
        elements = set(card.element for card in player.tableau)
        player.victory_points += len(elements) * vp_per
    
    def add_vp_per_stone(self, player: Player, vp_per: int, base_type: int, use_value: bool = False):
        """5. VP basierend auf Steinen"""
        if use_value:
            total = sum(stone.value for stone in player.stones 
                       if stone and stone.base_type == base_type)
            player.victory_points += total * vp_per
        else:
            count = sum(1 for stone in player.stones 
                       if stone and stone.base_type == base_type)
            player.victory_points += count * vp_per
    
    def draw(self, player: Player, count: int = 1):
        """6. Ziehe Karten vom Deck"""
        for _ in range(count):
            if self.deck:
                card = self.deck.pop()
                player.hand.append(card)
    
    def recall(self, player: Player, card: Card):
        """7. Rufe Karte aus Auslage zurück auf Hand"""
        if card in player.tableau:
            player.tableau.remove(card)
            player.hand.append(card)
    
    def discard_from_hand(self, player: Player, card: Card):
        """8. Lege Karte von Hand ab"""
        if card in player.hand:
            player.hand.remove(card)
            self.discard.append(card)
    
    def discard_from_tableau(self, player: Player, cards: List[Card]):
        """9. Lege Karten aus Auslage ab"""
        for card in cards:
            if card in player.tableau:
                player.tableau.remove(card)
                self.discard.append(card)
    
    def remove_stones(self, player: Player, base_type: int, count: int):
        """10. Entferne Runensteine"""
        removed = 0
        for i in range(len(player.stones)):
            if removed >= count:
                break
            if player.stones[i] and player.stones[i].base_type == base_type:
                player.stones[i] = None
                removed += 1
    
    def transform_stones(self, player: Player, base_type: int, new_value: int):
        """11. Ändere VALUE aller Steine"""
        for stone in player.stones:
            if stone and stone.base_type == base_type:
                stone.value = new_value
    
    def swap_stones(self, player: Player, from_base_type: int, to_base_type: int, count: int):
        """12. Ändere BASE_TYPE von Steinen"""
        swapped = 0
        
        # Spezialfall: [6] → 3×[3]
        if from_base_type == 6 and to_base_type == 3 and count == 3:
            for i in range(len(player.stones)):
                if player.stones[i] and player.stones[i].base_type == 6:
                    player.stones[i] = None
                    self.add_stones(player, [3, 3, 3])
                    return
        
        # Normaler Fall
        for i in range(len(player.stones)):
            if swapped >= count:
                break
            if player.stones[i] and player.stones[i].base_type == from_base_type:
                modifier = player.stone_modifiers.get(to_base_type, 0)
                player.stones[i] = Stone(base_type=to_base_type, value=to_base_type + modifier)
                swapped += 1
    
    def swap_all_stones(self, player: Player, to_base_type: int):
        """Spezialfall: Tausche ALLE Steine"""
        modifier = player.stone_modifiers.get(to_base_type, 0)
        for i in range(len(player.stones)):
            if player.stones[i]:
                player.stones[i] = Stone(base_type=to_base_type, value=to_base_type + modifier)
    
    # ===== ACTION INTERPRETER =====
    
    def execute_card_actions(self, player: Player, actions: List[Dict[str, Any]]):
        """Führt eine Liste von Actions automatisch aus"""
        for action in actions:
            action_type = action["type"]
            
            if action_type == "add_stones":
                self.add_stones(player, action["stones"])
            
            elif action_type == "add_vp":
                self.add_vp(player, action["amount"])
            
            elif action_type == "add_vp_per_creature":
                self.add_vp_per_creature(player, action["vp_per"], action.get("filter"))
            
            elif action_type == "add_vp_per_element":
                self.add_vp_per_element(player, action["vp_per"])
            
            elif action_type == "add_vp_per_stone":
                self.add_vp_per_stone(player, action["vp_per"], 
                                     action["base_type"], action.get("use_value", False))
            
            elif action_type == "draw":
                self.draw(player, action.get("count", 1))
            
            elif action_type == "recall_self":
                if self.current_card:
                    self.recall(player, self.current_card)
            
            elif action_type == "remove_stones":
                self.remove_stones(player, action["base_type"], action["count"])
            
            elif action_type == "transform_stones":
                self.transform_stones(player, action["base_type"], action["new_value"])
            
            elif action_type == "swap_all_stones":
                self.swap_all_stones(player, action["to_base_type"])
            
            elif action_type == "clear_all_stones_for_vp":
                total = player.get_stone_value()
                player.stones = [None] * len(player.stones)
                player.victory_points += total
            
            elif action_type == "expand_stone_slots":
                player.expand_stone_slots(action.get("additional", 2))
            
            elif action_type == "add_stone_modifier":
                base_type = action["base_type"]
                modifier = action["modifier"]
                if base_type not in player.stone_modifiers:
                    player.stone_modifiers[base_type] = 0
                player.stone_modifiers[base_type] += modifier
            
            elif action_type == "add_stones_per_creature":
                stone_type = action["stone_type"]
                filter_dict = action.get("filter")
                
                creatures = player.tableau
                if filter_dict:
                    if "element" in filter_dict:
                        element_str = filter_dict["element"]
                        element = Element[element_str] if isinstance(element_str, str) else element_str
                        creatures = [c for c in creatures if c.element == element]
                    if "location" in filter_dict:
                        if filter_dict["location"] == "hand":
                            creatures = player.hand
                
                count = len(creatures)
                stones = [stone_type] * count
                self.add_stones(player, stones)
            
            elif action_type == "add_stones_per_element":
                stone_type = action["stone_type"]
                elements = set(card.element for card in player.tableau)
                count = len(elements)
                stones = [stone_type] * count
                self.add_stones(player, stones)
            
            elif action_type == "move_to_deck":
                if self.current_card and self.current_card in player.tableau:
                    player.tableau.remove(self.current_card)
                    self.deck.append(self.current_card)
            
            elif action_type == "add_cost_modifier":
                # TODO: Später implementieren
                pass
            
            else:
                print(f"⚠️ Unbekannter Action Type: {action_type}")
    
    # ===== SPIEL-PHASEN =====
    
    def start_draft_phase(self):
        """Starte Draft-Phase"""
        self.phase = "draft"
        cards_per_player = 2
        
        self.market = []
        for _ in range(len(self.players) * cards_per_player):
            if self.deck:
                self.market.append(self.deck.pop())
        
        player_ids = list(range(len(self.players)))
        self.draft_order = player_ids + player_ids[::-1]
        self.draft_position = 0
        
        self.draft_selections = {p.id: [] for p in self.players}
    
    def get_current_draft_player(self) -> Optional[Player]:
        """Wer ist dran beim Draft?"""
        if self.phase != "draft" or self.draft_position >= len(self.draft_order):
            return None
        return self.players[self.draft_order[self.draft_position]]
    
    def draft_pick(self, card: Card) -> bool:
        """Spieler wählt Karte im Draft"""
        if self.phase != "draft":
            return False
        
        current_player = self.get_current_draft_player()
        if not current_player or card not in self.market:
            return False
        
        self.draft_selections[current_player.id].append(card)
        self.market.remove(card)
        
        self.draft_position += 1
        
        if self.draft_position >= len(self.draft_order):
            self._finish_draft()
        
        return True
    
    def _finish_draft(self):
        """Beende Draft-Phase"""
        for player_id, cards in self.draft_selections.items():
            player = self.players[player_id]
            player.hand.extend(cards)
        
        self.phase = "action"
    
    def sell_card(self, player: Player, card: Card) -> bool:
        """Verkaufe Karte für Ressourcen"""
        if card not in player.hand:
            return False
        
        rewards = {
            Element.FIRE: [1, 1, 1],
            Element.EARTH: [1, 1, 1, 1],
            Element.AIR: [1, 3],
            Element.WATER: [3],
            Element.DRAGON: [6]
        }
        
        stones = rewards.get(card.element, [1])
        overflow = player.add_stones(stones)
        
        player.hand.remove(card)
        self.discard.append(card)
        
        return True
    
    def summon_card(self, player: Player, card: Card, stone_indices: List[int]) -> bool:
        """Beschwöre Karte"""
        if card not in player.hand:
            return False
        
        if len(player.tableau) >= player.max_tableau_size:
            return False
        
        total = sum(player.stones[i].value for i in stone_indices 
                   if 0 <= i < len(player.stones) and player.stones[i] is not None)
        
        if total < card.cost:
            return False
        
        if card.has_timing(EffectTiming.IMMEDIATE):
            if not card.can_execute_effect(self, player, EffectTiming.IMMEDIATE):
                return False
        
        player.spend_stones(stone_indices)
        
        player.hand.remove(card)
        player.tableau.append(card)
        
        # IMMEDIATE Effekt ausführen
        if card.has_timing(EffectTiming.IMMEDIATE):
            self.current_card = card
            
            if card.has_simple_effect():
                # Automatisch ausführbare Actions
                self.execute_card_actions(player, card.effect_actions)
            elif card.effect_function:
                # Komplexe Effekte (Decision-System)
                card.effect_function(self, player)
            
            self.current_card = None
        
        return True
    
    def start_activation_phase(self):
        """Starte Aktivierungsphase"""
        self.phase = "activation"
        
        for player in self.players:
            for card in player.tableau:
                if card.has_timing(EffectTiming.ACTIVATION):
                    if card.can_execute_effect(self, player, EffectTiming.ACTIVATION):
                        self.current_card = card
                        
                        if card.has_simple_effect():
                            self.execute_card_actions(player, card.effect_actions)
                        elif card.effect_function:
                            card.effect_function(self, player)
                        
                        self.current_card = None
    
    def check_win_condition(self) -> Optional[Player]:
        """Prüfe Siegbedingung"""
        for player in self.players:
            if player.victory_points >= 60:
                return player
        
        if self.current_round > self.max_rounds:
            return max(self.players, key=lambda p: p.victory_points)
        
        return None
    
    def next_round(self):
        """Nächste Runde"""
        self.current_round += 1
        
        for player in self.players:
            player.max_tableau_size = self.current_round


if __name__ == "__main__":
    print("Vale of Eternity - Game Engine V2 Test\n")
    
    # Importiere Datenbank
    import sys
    sys.path.append('/mnt/user-data/outputs')
    from vale_cards_database_v2 import SIMPLE_CARDS
    
    # Erstelle Spiel
    game = ValeGame(["Alice", "Bob"])
    alice = game.players[0]
    
    print(f"✅ Game erstellt mit {len(game.players)} Spielern")
    print(f"✅ Player: {alice.name}\n")
    
    # Teste einfache Karte
    salamander = next(c for c in SIMPLE_CARDS if c.name == "Salamander")
    card = Card(
        id=salamander.id,
        name=salamander.name,
        element=salamander.element,
        cost=salamander.cost,
        timings=[EffectTiming.ACTIVATION],
        effect_actions=salamander.effect_actions
    )
    
    print(f"Teste Karte: {card.name}")
    print(f"  Actions: {card.effect_actions}")
    
    # Führe Actions aus
    game.execute_card_actions(alice, card.effect_actions)
    
    print(f"\nNach Effekt:")
    print(f"  Steine: {alice.get_stones_info()}")
    print(f"  VP: {alice.victory_points}")
    
    print("\n🎉 Action-Interpreter funktioniert!")
