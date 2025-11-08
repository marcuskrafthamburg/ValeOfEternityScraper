"""
Vale of Eternity - Karten-Test (KORRIGIERT)
Testet random einfache Karten mit korrektem Setup

Ausführen: python vale_test_karten.py [anzahl]
"""

import sys
import random
from datetime import datetime

sys.path.insert(0, '/mnt/project')

from vale_game_v2 import ValeGame, Card, Element, EffectTiming
from vale_cards_database_v2 import SIMPLE_CARDS

class CardTester:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0
        
    def log(self, msg):
        print(msg)
        self.results.append(msg)
    
    def test_card(self, card_data):
        self.log(f"\n{'='*70}")
        self.log(f"TEST: {card_data.name} ({card_data.id})")
        self.log(f"Element: {card_data.element.value} | Kosten: {card_data.cost} | Timing: {card_data.timing.value}")
        self.log(f"{'='*70}")
        
        # Neues Spiel
        game = ValeGame(["TestPlayer"])
        player = game.players[0]
        
        # Timing konvertieren
        timings = []
        if card_data.timing == EffectTiming.IMMEDIATE:
            timings = [EffectTiming.IMMEDIATE]
        elif card_data.timing == EffectTiming.ACTIVATION:
            timings = [EffectTiming.ACTIVATION]
        elif card_data.timing == EffectTiming.PERSISTENT:
            timings = [EffectTiming.PERSISTENT]
        elif card_data.timing == EffectTiming.IMMEDIATE_ACTIVATION:
            timings = [EffectTiming.IMMEDIATE, EffectTiming.ACTIVATION]
        elif card_data.timing == EffectTiming.IMMEDIATE_PERSISTENT:
            timings = [EffectTiming.IMMEDIATE, EffectTiming.PERSISTENT]
        
        # Karte erstellen
        card = Card(
            id=card_data.id,
            name=card_data.name,
            element=card_data.element,
            cost=card_data.cost,
            timings=timings,
            effect_actions=card_data.effect_actions,
            family=card_data.family,
            notes=card_data.notes
        )
        
        # === SETUP VOR DEM TEST ===
        
        # 1. Deck mit Karten füllen (für draw-Effekte)
        for i in range(10):
            game.deck.append(Card(
                id=f"deck_{i}", name=f"DeckCard{i}", element=Element.FIRE,
                cost=1, timings=[EffectTiming.IMMEDIATE], effect_actions=[]
            ))
        
        # 2. Tableau mit verschiedenen Kreaturen (für filter-Effekte)
        elements = [Element.FIRE, Element.WATER, Element.EARTH]
        for i, elem in enumerate(elements):
            player.tableau.append(Card(
                id=f"tableau_{i}", name=f"Creature{i}", element=elem,
                cost=i+1, timings=[EffectTiming.ACTIVATION], effect_actions=[]
            ))
        
        # 3. Die zu testende Karte ins Tableau
        player.tableau.append(card)
        
        # 4. Hand mit Karten (für hand-basierte Effekte)
        for i in range(2):
            player.hand.append(Card(
                id=f"hand_{i}", name=f"HandCard{i}", element=Element.AIR,
                cost=2, timings=[EffectTiming.IMMEDIATE], effect_actions=[]
            ))
        
        # 5. Steine geben (für stone-basierte Effekte)
        player.add_stones([1, 3, 6])
        
        # === SETUP FERTIG, JETZT ZUSTAND LOGGEN ===
        
        self.log(f"\nSETUP:")
        self.log(f"  - 10 Karten im Deck")
        self.log(f"  - 3 andere Kreaturen im Tableau (FIRE/WATER/EARTH)")
        self.log(f"  - Zu testende Karte: '{card.name}' im Tableau")
        self.log(f"  - 2 Karten auf Hand")
        self.log(f"  - 3 Steine: [1], [3], [6]")
        
        # Zustand VOR Effekt
        vp_before = player.victory_points
        stones_before = player.get_stones_info()
        hand_before = len(player.hand)
        tableau_before = len(player.tableau)
        deck_before = len(game.deck)
        
        self.log(f"\n🔵 VOR EFFEKT:")
        self.log(f"  VP: {vp_before}")
        self.log(f"  Steine: {stones_before}")
        self.log(f"  Hand: {hand_before} Karten")
        self.log(f"  Tableau: {tableau_before} Kreaturen")
        self.log(f"  Deck: {deck_before} Karten")
        
        # Actions loggen
        self.log(f"\n⚡ ACTIONS:")
        for i, action in enumerate(card_data.effect_actions, 1):
            self.log(f"  {i}. {action}")
        
        # === EFFEKT AUSFÜHREN ===
        try:
            game.current_card = card
            game.execute_card_actions(player, card_data.effect_actions)
            game.current_card = None
            
            # Zustand NACH Effekt
            vp_after = player.victory_points
            stones_after = player.get_stones_info()
            hand_after = len(player.hand)
            tableau_after = len(player.tableau)
            deck_after = len(game.deck)
            
            self.log(f"\n🟢 NACH EFFEKT:")
            self.log(f"  VP: {vp_after}")
            self.log(f"  Steine: {stones_after}")
            self.log(f"  Hand: {hand_after} Karten")
            self.log(f"  Tableau: {tableau_after} Kreaturen")
            self.log(f"  Deck: {deck_after} Karten")
            
            # Änderungen zeigen
            self.log(f"\n📊 ÄNDERUNGEN:")
            vp_delta = vp_after - vp_before
            hand_delta = hand_after - hand_before
            tableau_delta = tableau_after - tableau_before
            deck_delta = deck_after - deck_before
            
            if vp_delta != 0:
                self.log(f"  VP: {vp_before} → {vp_after} ({vp_delta:+d})")
            if stones_before != stones_after:
                self.log(f"  Steine verändert: {stones_before} → {stones_after}")
            if hand_delta != 0:
                self.log(f"  Hand: {hand_before} → {hand_after} ({hand_delta:+d})")
            if tableau_delta != 0:
                self.log(f"  Tableau: {tableau_before} → {tableau_after} ({tableau_delta:+d})")
            if deck_delta != 0:
                self.log(f"  Deck: {deck_before} → {deck_after} ({deck_delta:+d})")
            
            if vp_delta == 0 and stones_before == stones_after and hand_delta == 0 and tableau_delta == 0 and deck_delta == 0:
                self.log(f"  (Keine sichtbaren Änderungen - evtl. Modifier)")
            
            self.log(f"\n✅ TEST ERFOLGREICH")
            self.passed += 1
            return True
            
        except Exception as e:
            self.log(f"\n❌ TEST FEHLGESCHLAGEN")
            self.log(f"  Fehler: {str(e)}")
            import traceback
            self.log(f"  Traceback:\n{traceback.format_exc()}")
            self.failed += 1
            return False
    
    def run(self, num_cards=10):
        self.log("=" * 70)
        self.log("VALE OF ETERNITY - KARTEN-TEST (KORRIGIERT)")
        self.log(f"Datum: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log("=" * 70)
        
        self.log(f"\nVerfügbare Karten:")
        self.log(f"  Einfache (testbare): {len(SIMPLE_CARDS)}")
        
        # Random Karten auswählen
        to_test = random.sample(SIMPLE_CARDS, min(num_cards, len(SIMPLE_CARDS)))
        self.log(f"\nTeste {len(to_test)} zufällige Karten...")
        
        # Tests durchführen
        for card in to_test:
            self.test_card(card)
        
        # Zusammenfassung
        self.log(f"\n{'='*70}")
        self.log("📊 ZUSAMMENFASSUNG")
        self.log(f"{'='*70}")
        self.log(f"Tests gesamt: {self.passed + self.failed}")
        self.log(f"✅ Erfolgreich: {self.passed}")
        self.log(f"❌ Fehlgeschlagen: {self.failed}")
        
        if self.failed == 0:
            self.log(f"\n🎉 ALLE TESTS BESTANDEN!")
        else:
            self.log(f"\n⚠️  {self.failed} Test(s) fehlgeschlagen")
        
        # Speichern
        filename = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = f"/mnt/user-data/outputs/{filename}"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.results))
        
        self.log(f"\n📄 Ergebnisse gespeichert: {filepath}")


if __name__ == "__main__":
    num = 10
    if len(sys.argv) > 1:
        num = int(sys.argv[1])
    
    tester = CardTester()
    tester.run(num_cards=num)
