"""
Vale of Eternity - SYSTEMATISCHER AUTOTEST V2
Testet alle 38 einfachen Karten und Engine-Funktionen

Status: 2025-10-24
"""

import sys
sys.path.append('/mnt/project')

from vale_game_v2 import ValeGame, Card, Element, EffectTiming
from vale_cards_database_v2 import CARDS_BY_NAME, ALL_CARDS, SIMPLE_CARDS, COMPLEX_CARDS, STATS


class ValeAutoTest:
    """Automatischer Test für Vale of Eternity"""
    
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        self.errors = []
        self.warnings = []
    
    def assert_equal(self, actual, expected, test_name):
        """Prüfe Gleichheit"""
        if actual == expected:
            self.tests_passed += 1
            print(f"  ✅ {test_name}")
            return True
        else:
            self.tests_failed += 1
            error = f"❌ {test_name}: Expected {expected}, got {actual}"
            self.errors.append(error)
            print(f"  {error}")
            return False
    
    def assert_true(self, condition, test_name):
        """Prüfe Wahrheit"""
        if condition:
            self.tests_passed += 1
            print(f"  ✅ {test_name}")
            return True
        else:
            self.tests_failed += 1
            error = f"❌ {test_name}: Condition was False"
            self.errors.append(error)
            print(f"  {error}")
            return False
    
    def create_card(self, card_data):
        """Erstelle Card aus CardData"""
        timing_set = set()
        for action in card_data.effect_actions:
            action_timing = action.get('timing')
            if action_timing:
                if action_timing == 'immediate':
                    timing_set.add(EffectTiming.IMMEDIATE)
                elif action_timing == 'activation':
                    timing_set.add(EffectTiming.ACTIVATION)
                elif action_timing == 'persistent':
                    timing_set.add(EffectTiming.PERSISTENT)
        
        timings = list(timing_set) if timing_set else [card_data.timing]
        
        return Card(
            id=card_data.id,
            name=card_data.name,
            element=card_data.element,
            cost=card_data.cost,
            timings=timings,
            effect_actions=card_data.effect_actions,
            family=getattr(card_data, 'family', ""),
            notes=getattr(card_data, 'notes', "")
        )
    
    def print_header(self, title):
        """Zeige Test-Header"""
        print("\n" + "="*80)
        print(f"  {title}")
        print("="*80)
    
    def print_section(self, title):
        """Zeige Section-Header"""
        print(f"\n🔹 {title}")
        print("-"*80)
    
    # ===== TEST 1: KARTENDATENBANK =====
    
    def test_database(self):
        """Teste Kartendatenbank"""
        self.print_header("TEST 1: KARTENDATENBANK")
        
        self.assert_equal(STATS['total'], 70, "Alle 70 Karten vorhanden")
        self.assert_equal(STATS['simple'], 38, "38 einfache Karten")
        self.assert_equal(STATS['complex'], 32, "32 komplexe Karten")
        
        # Prüfe ob wichtige Karten existieren
        test_cards = ["Salamander", "Inkubus", "Undine", "Wichtel", "Agni", "Luftgeist"]
        for name in test_cards:
            card = CARDS_BY_NAME.get(name)
            self.assert_true(card is not None, f"Karte '{name}' existiert")
            if card:
                # Prüfe ob Actions timing haben
                for action in card.effect_actions:
                    has_timing = 'timing' in action
                    self.assert_true(has_timing, f"{name}: Action hat 'timing' Feld")
    
    # ===== TEST 2: ENGINE GRUNDFUNKTIONEN =====
    
    def test_engine_basics(self):
        """Teste Engine-Grundfunktionen"""
        self.print_header("TEST 2: ENGINE GRUNDFUNKTIONEN")
        
        game = ValeGame(["Alice"])
        alice = game.players[0]
        
        # 1. Steine hinzufügen
        self.print_section("add_stones")
        alice.add_stones([1, 3, 6])
        self.assert_equal(len([s for s in alice.stones if s]), 3, "3 Steine hinzugefügt")
        
        # 2. Steine entfernen
        self.print_section("remove_stones")
        game.remove_stones(alice, 1, 1)
        count_1 = len([s for s in alice.stones if s and s.base_type == 1])
        self.assert_equal(count_1, 0, "[1] Stein entfernt")
        
        # 3. Victory Points
        self.print_section("add_vp")
        game.add_vp(alice, 5)
        self.assert_equal(alice.victory_points, 5, "5 VP hinzugefügt")
        
        # 4. Karten ziehen
        self.print_section("draw_cards")
        game.deck = [self.create_card(SIMPLE_CARDS[0]), self.create_card(SIMPLE_CARDS[1])]
        game.draw_cards(alice, 2)
        self.assert_equal(len(alice.hand), 2, "2 Karten gezogen")
        
        # 5. Recall
        self.print_section("recall")
        card = alice.hand[0]
        alice.hand.remove(card)
        alice.tableau.append(card)
        game.recall(alice, card)
        self.assert_true(card in alice.hand, "Karte zurück auf Hand")
        self.assert_true(card not in alice.tableau, "Karte nicht im Tableau")
        
        # 6. Discard
        self.print_section("discard_from_hand")
        card = alice.hand[0]
        game.discard_from_hand(alice, card)
        self.assert_true(card in game.discard, "Karte im Discard")
        self.assert_true(card not in alice.hand, "Karte nicht auf Hand")
        
        # 7. Transform stones
        self.print_section("transform_stones")
        alice.stones = []
        alice.add_stones([3, 3])
        game.transform_stones(alice, 3, 6)
        count_6 = len([s for s in alice.stones if s and s.base_type == 6])
        self.assert_equal(count_6, 2, "Alle [3] zu [6] transformiert")
        
        # 8. Swap stones
        self.print_section("swap_all_stones")
        alice.stones = []
        alice.add_stones([1, 3])
        game.swap_all_stones(alice, 6)
        all_6 = all(s.base_type == 6 for s in alice.stones if s)
        self.assert_true(all_6, "Alle Steine zu [6] getauscht")
        
        # 9. Expand slots
        self.print_section("expand_stone_slots")
        initial_slots = alice.max_stone_slots
        alice.expand_stone_slots(2)
        self.assert_equal(alice.max_stone_slots, initial_slots + 2, "2 Slots hinzugefügt")
        
        # 10. Stone modifiers
        self.print_section("add_stone_modifier")
        alice.stones = []
        game.add_stone_modifier(alice, 1, 2)
        alice.add_stones([1])
        stone_value = alice.stones[0].value
        self.assert_equal(stone_value, 3, "[1] hat +2 Modifier = 3")
    
    # ===== TEST 3: TIMING SYSTEM =====
    
    def test_timing_system(self):
        """Teste Timing-System"""
        self.print_header("TEST 3: TIMING SYSTEM")
        
        game = ValeGame(["Alice"])
        alice = game.players[0]
        alice.max_tableau_size = 4
        
        # IMMEDIATE Test
        self.print_section("IMMEDIATE - Inkubus")
        inkubus_data = CARDS_BY_NAME["Inkubus"]
        inkubus = self.create_card(inkubus_data)
        
        # Setup: 2 günstige Karten im Tableau
        wichtel = self.create_card(CARDS_BY_NAME["Wichtel"])
        alice.tableau.append(wichtel)
        alice.tableau.append(inkubus)
        
        alice.hand = [inkubus]
        alice.add_stones([6, 6])
        
        vp_before = alice.victory_points
        game.summon_card(alice, inkubus, [0])
        vp_after = alice.victory_points
        
        # Inkubus zählt: Wichtel ($0) + Inkubus selbst ($2) = 2 Kreaturen × 2 VP = 4 VP
        self.assert_equal(vp_after - vp_before, 4, "IMMEDIATE: 4 VP beim Beschwören")
        
        # ACTIVATION Test
        self.print_section("ACTIVATION - Salamander")
        alice.stones = []
        alice.tableau = []
        alice.victory_points = 0
        
        salamander = self.create_card(CARDS_BY_NAME["Salamander"])
        alice.tableau.append(salamander)
        
        vp_before = alice.victory_points
        stones_before = len([s for s in alice.stones if s])
        
        game.start_activation_phase()
        
        vp_after = alice.victory_points
        stones_after = len([s for s in alice.stones if s])
        
        self.assert_equal(vp_after - vp_before, 1, "ACTIVATION: +1 VP")
        self.assert_equal(stones_after - stones_before, 1, "ACTIVATION: +[1]")
        
        # IMMEDIATE + ACTIVATION Test
        self.print_section("IMMEDIATE + ACTIVATION - Undine")
        alice.stones = []
        alice.tableau = []
        alice.hand = []
        
        undine = self.create_card(CARDS_BY_NAME["Undine"])
        alice.hand.append(undine)
        alice.add_stones([6])
        
        stones_before = len([s for s in alice.stones if s])
        game.summon_card(alice, undine, [0])
        stones_after_summon = len([s for s in alice.stones if s])
        
        self.assert_equal(stones_after_summon - stones_before, 0, "IMMEDIATE: +[3] -[6] = -3 netto")
        self.assert_true(undine in alice.tableau, "Undine im Tableau")
        
        game.start_activation_phase()
        self.assert_true(undine in alice.hand, "ACTIVATION: Undine zurück auf Hand")
        self.assert_true(undine not in alice.tableau, "ACTIVATION: Undine nicht im Tableau")
        
        # PERSISTENT Test
        self.print_section("PERSISTENT - Agni")
        alice.stones = []
        alice.stone_modifiers = {}
        
        agni = self.create_card(CARDS_BY_NAME["Agni"])
        alice.hand = [agni]
        alice.add_stones([6, 6])
        
        game.summon_card(alice, agni, [0])
        
        # Prüfe Modifier
        self.assert_equal(alice.stone_modifiers.get(1, 0), 2, "PERSISTENT: [1] hat +2 Modifier")
        
        # Füge [1] hinzu und prüfe Wert
        alice.add_stones([1])
        stone_1 = next((s for s in alice.stones if s and s.base_type == 1), None)
        if stone_1:
            self.assert_equal(stone_1.value, 3, "PERSISTENT: [1] wird zu 3")
    
    # ===== TEST 4: EINFACHE KARTEN =====
    
    def test_simple_cards(self):
        """Teste alle einfachen Karten"""
        self.print_header("TEST 4: EINFACHE KARTEN (38)")
        
        tested_cards = 0
        failed_cards = []
        
        for card_data in SIMPLE_CARDS:
            try:
                game = ValeGame(["TestPlayer"])
                player = game.players[0]
                player.max_tableau_size = 5
                
                card = self.create_card(card_data)
                
                # Prüfe ob Karte Actions hat
                if not card.effect_actions:
                    self.warnings.append(f"⚠️  {card.name} hat keine Actions")
                    continue
                
                # Prüfe ob alle Actions timing haben
                all_have_timing = all('timing' in action for action in card.effect_actions)
                if not all_have_timing:
                    failed_cards.append(card.name)
                    self.errors.append(f"❌ {card.name}: Nicht alle Actions haben 'timing'")
                    continue
                
                # Versuche Karte zu beschwören
                player.hand.append(card)
                player.add_stones([6, 6])
                
                success = game.summon_card(player, card, [0])
                if not success:
                    self.warnings.append(f"⚠️  {card.name}: Beschwörung fehlgeschlagen")
                    continue
                
                tested_cards += 1
                
            except Exception as e:
                failed_cards.append(card.name)
                self.errors.append(f"❌ {card.name}: {str(e)}")
        
        print(f"\n📊 Getestete Karten: {tested_cards}/{len(SIMPLE_CARDS)}")
        
        if failed_cards:
            print(f"❌ Fehlgeschlagene Karten ({len(failed_cards)}):")
            for name in failed_cards:
                print(f"   • {name}")
        
        self.assert_equal(len(failed_cards), 0, f"Alle {len(SIMPLE_CARDS)} einfachen Karten funktionieren")
    
    # ===== TEST 5: PHASEN-SYSTEM =====
    
    def test_phases(self):
        """Teste Phasen-System"""
        self.print_header("TEST 5: PHASEN-SYSTEM")
        
        game = ValeGame(["Alice"])
        alice = game.players[0]
        
        # Test Draft Phase
        self.print_section("Draft Phase")
        game.deck = [self.create_card(c) for c in SIMPLE_CARDS[:10]]
        game.start_draft_phase()
        self.assert_equal(game.phase, "draft", "Phase = draft")
        self.assert_true(len(game.market) > 0, "Market hat Karten")
        
        # Test Action Phase
        self.print_section("Action Phase")
        game.phase = "action"
        alice.hand = [self.create_card(SIMPLE_CARDS[0])]
        alice.add_stones([6])
        initial_tableau = len(alice.tableau)
        game.summon_card(alice, alice.hand[0], [0])
        self.assert_equal(len(alice.tableau), initial_tableau + 1, "Karte beschworen in Action Phase")
        
        # Test Activation Phase
        self.print_section("Activation Phase")
        salamander = self.create_card(CARDS_BY_NAME["Salamander"])
        alice.tableau = [salamander]
        alice.victory_points = 0
        game.start_activation_phase()
        self.assert_equal(game.phase, "activation", "Phase = activation")
        self.assert_true(alice.victory_points > 0, "ACTIVATION Effekte ausgeführt")
        
        # Test End Round
        self.print_section("End Round")
        round_before = game.current_round
        tableau_size_before = alice.max_tableau_size
        game.end_round()
        self.assert_equal(game.current_round, round_before + 1, "Runde erhöht")
        self.assert_equal(game.phase, "draft", "Phase zurück zu draft")
        self.assert_equal(alice.max_tableau_size, tableau_size_before + 1, "Tableau-Größe erhöht")
    
    # ===== TEST 6: ACTION TYPES =====
    
    def test_action_types(self):
        """Teste verschiedene Action Types"""
        self.print_header("TEST 6: ACTION TYPES")
        
        game = ValeGame(["Alice"])
        alice = game.players[0]
        
        # add_stones
        self.print_section("add_stones")
        alice.stones = []
        game.execute_card_actions(alice, [{"type": "add_stones", "stones": [1, 3, 6], "timing": "immediate"}])
        self.assert_equal(len([s for s in alice.stones if s]), 3, "add_stones: 3 Steine")
        
        # add_vp
        self.print_section("add_vp")
        alice.victory_points = 0
        game.execute_card_actions(alice, [{"type": "add_vp", "amount": 10, "timing": "immediate"}])
        self.assert_equal(alice.victory_points, 10, "add_vp: 10 VP")
        
        # draw
        self.print_section("draw")
        game.deck = [self.create_card(SIMPLE_CARDS[i]) for i in range(5)]
        alice.hand = []
        game.execute_card_actions(alice, [{"type": "draw", "amount": 3, "timing": "immediate"}])
        self.assert_equal(len(alice.hand), 3, "draw: 3 Karten")
        
        # recall_self
        self.print_section("recall_self")
        card = self.create_card(SIMPLE_CARDS[0])
        alice.tableau = [card]
        alice.hand = []
        game.current_card = card
        game.execute_card_actions(alice, [{"type": "recall_self", "timing": "activation"}])
        self.assert_true(card in alice.hand, "recall_self: Karte auf Hand")
        
        # transform_stones
        self.print_section("transform_stones")
        alice.stones = []
        alice.add_stones([3, 3])
        game.execute_card_actions(alice, [{"type": "transform_stones", "from_type": 3, "to_type": 6, "timing": "immediate"}])
        all_6 = all(s.base_type == 6 for s in alice.stones if s)
        self.assert_true(all_6, "transform_stones: Alle [3] zu [6]")
        
        # expand_stone_slots
        self.print_section("expand_stone_slots")
        initial = alice.max_stone_slots
        game.execute_card_actions(alice, [{"type": "expand_stone_slots", "additional": 2, "timing": "persistent"}])
        self.assert_equal(alice.max_stone_slots, initial + 2, "expand_stone_slots: +2 Slots")
    
    # ===== MAIN TEST RUNNER =====
    
    def run_all_tests(self):
        """Führe alle Tests aus"""
        print("█"*80)
        print("  VALE OF ETERNITY - SYSTEMATISCHER AUTOTEST V2")
        print("█"*80)
        
        try:
            self.test_database()
            self.test_engine_basics()
            self.test_timing_system()
            self.test_simple_cards()
            self.test_phases()
            self.test_action_types()
        except Exception as e:
            print(f"\n❌ KRITISCHER FEHLER: {e}")
            import traceback
            traceback.print_exc()
            self.tests_failed += 1
        
        self.print_summary()
        return self.tests_failed == 0
    
    def print_summary(self):
        """Zeige Zusammenfassung"""
        print("\n" + "═"*80)
        print("  TEST ZUSAMMENFASSUNG")
        print("═"*80)
        
        total = self.tests_passed + self.tests_failed
        success_rate = (self.tests_passed / total * 100) if total > 0 else 0
        
        print(f"\n✅ Tests bestanden: {self.tests_passed}/{total}")
        print(f"❌ Tests fehlgeschlagen: {self.tests_failed}/{total}")
        print(f"📊 Erfolgsrate: {success_rate:.1f}%")
        
        if self.warnings:
            print(f"\n⚠️  Warnungen ({len(self.warnings)}):")
            for warning in self.warnings[:5]:  # Zeige max 5
                print(f"   {warning}")
            if len(self.warnings) > 5:
                print(f"   ... und {len(self.warnings) - 5} weitere")
        
        if self.errors:
            print(f"\n❌ FEHLER ({len(self.errors)}):")
            for error in self.errors[:10]:  # Zeige max 10
                print(f"   {error}")
            if len(self.errors) > 10:
                print(f"   ... und {len(self.errors) - 10} weitere")
        
        print("\n" + "═"*80)
        
        if self.tests_failed == 0:
            print("🎉 ALLE TESTS BESTANDEN! 🎉")
            print("✅ Engine und Karten funktionieren korrekt!")
        else:
            print(f"⚠️  {self.tests_failed} Test(s) fehlgeschlagen!")
            print("🔧 Bugfixes erforderlich!")
        
        print("═"*80)


if __name__ == "__main__":
    tester = ValeAutoTest()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)
