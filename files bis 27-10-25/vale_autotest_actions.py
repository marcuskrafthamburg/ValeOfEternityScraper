"""
Vale of Eternity - Automatischer Karten-Test
Testet random einfache Karten und schreibt Feedback in Textfile

Ausführen: python vale_autotest_actions.py
"""

import sys
import random
from datetime import datetime

# Importiere Module aus Projektverzeichnis
sys.path.insert(0, '/mnt/project')

from vale_game_v2 import ValeGame, Card, Element, EffectTiming
from vale_cards_database_v2 import SIMPLE_CARDS, ALL_CARDS

class CardTester:
    """Testet Karten automatisch und loggt Ergebnisse"""
    
    def __init__(self, output_file="test_results.txt"):
        self.output_file = output_file
        self.results = []
        self.tests_passed = 0
        self.tests_failed = 0
        
    def log(self, message):
        """Schreibe Log-Nachricht"""
        print(message)
        self.results.append(message)
    
    def test_card(self, card_data):
        """Teste eine einzelne Karte"""
        self.log(f"\n{'='*60}")
        self.log(f"TESTE: {card_data.name} ({card_data.id})")
        self.log(f"Element: {card_data.element.value} | Kosten: {card_data.cost} | Timing: {card_data.timing.value}")
        self.log(f"{'='*60}")
        
        # Erstelle neues Spiel für jeden Test
        game = ValeGame(["TestPlayer"])
        player = game.players[0]
        
        # Ausgangszustand loggen
        self.log(f"\nVOR EFFEKT:")
        self.log(f"  VP: {player.victory_points}")
        self.log(f"  Steine: {player.get_stones_info()}")
        self.log(f"  Hand: {len(player.hand)} Karten")
        self.log(f"  Tableau: {len(player.tableau)} Karten")
        
        # Erstelle Card-Objekt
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
        
        # Füge Karte zum Tableau hinzu (für Tests die Tableau brauchen)
        player.tableau.append(card)
        
        # Füge ein paar Test-Karten zur Hand hinzu
        for i in range(3):
            test_card = Card(
                id=f"test_{i}",
                name=f"TestCard_{i}",
                element=Element.FIRE,
                cost=i+1,
                timings=[EffectTiming.IMMEDIATE],
                effect_actions=[]
            )
            player.hand.append(test_card)
        
        # Actions loggen
        self.log(f"\nACTIONS:")
        for i, action in enumerate(card_data.effect_actions):
            self.log(f"  {i+1}. {action}")
        
        try:
            # Führe Effekt aus
            game.current_card = card
            game.execute_card_actions(player, card_data.effect_actions)
            game.current_card = None
            
            # Ergebnis loggen
            self.log(f"\nNACH EFFEKT:")
            self.log(f"  VP: {player.victory_points}")
            self.log(f"  Steine: {player.get_stones_info()}")
            self.log(f"  Hand: {len(player.hand)} Karten")
            self.log(f"  Tableau: {len(player.tableau)} Karten")
            
            # Erfolg
            self.log(f"\n✅ TEST ERFOLGREICH")
            self.tests_passed += 1
            return True
            
        except Exception as e:
            # Fehler
            self.log(f"\n❌ TEST FEHLGESCHLAGEN")
            self.log(f"  Fehler: {str(e)}")
            self.tests_failed += 1
            return False
    
    def run_tests(self, num_cards=10):
        """Führe Tests für random Karten aus"""
        self.log("=" * 70)
        self.log("VALE OF ETERNITY - AUTOMATISCHER KARTENTEST")
        self.log(f"Datum: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log("=" * 70)
        
        self.log(f"\nVerfügbare Karten:")
        self.log(f"  Gesamt: {len(ALL_CARDS)}")
        self.log(f"  Einfach (testbar): {len(SIMPLE_CARDS)}")
        
        # Wähle random Karten
        cards_to_test = random.sample(SIMPLE_CARDS, min(num_cards, len(SIMPLE_CARDS)))
        
        self.log(f"\nTeste {len(cards_to_test)} zufällige Karten...")
        
        # Teste jede Karte
        for card_data in cards_to_test:
            self.test_card(card_data)
        
        # Zusammenfassung
        self.log(f"\n{'='*70}")
        self.log("ZUSAMMENFASSUNG")
        self.log(f"{'='*70}")
        self.log(f"Tests gesamt: {self.tests_passed + self.tests_failed}")
        self.log(f"✅ Erfolgreich: {self.tests_passed}")
        self.log(f"❌ Fehlgeschlagen: {self.tests_failed}")
        
        if self.tests_failed == 0:
            self.log(f"\n🎉 ALLE TESTS BESTANDEN!")
        else:
            self.log(f"\n⚠️  {self.tests_failed} Tests fehlgeschlagen")
        
        # Schreibe Ergebnisse in Datei
        self.save_results()
    
    def save_results(self):
        """Speichere Testergebnisse in Datei"""
        filepath = f"/mnt/user-data/outputs/{self.output_file}"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.results))
        
        print(f"\n📄 Ergebnisse gespeichert in: {filepath}")


if __name__ == "__main__":
    # Anzahl der zu testenden Karten (default: 10)
    num_tests = 10
    if len(sys.argv) > 1:
        num_tests = int(sys.argv[1])
    
    # Erstelle Tester und führe Tests aus
    tester = CardTester(output_file=f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    tester.run_tests(num_cards=num_tests)
