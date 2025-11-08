"""
Vale of Eternity - Random Karten-Tester V2
Mit ECHTER Beschwörung und Kostenabzug
"""

import sys
import random
import os
from datetime import datetime

sys.path.append('/mnt/user-data/outputs')

from vale_game_v2 import ValeGame, Card, Element, EffectTiming
from vale_cards_database_v2 import SIMPLE_CARDS, CARDS_BY_NAME

FEEDBACK_FILE = "/Users/marcuskraft/Library/Mobile Documents/com~apple~CloudDocs/Arbeit/Weiterbildung/Ressourcen/repos/ValeOfEternityScraper/test_feedback.txt"

def create_card_from_data(card_data):
    """Erstelle Card-Objekt aus CardData"""
    return Card(
        id=card_data.id,
        name=card_data.name,
        element=card_data.element,
        cost=card_data.cost,
        timings=[card_data.timing],
        effect_actions=card_data.effect_actions,
        notes=card_data.notes
    )

def setup_for_card(game, player, card_data):
    """
    Erstelle sinnvolles Setup für Karte:
    - Genug Steine zum Bezahlen
    - Passende Kreaturen im Tableau/Hand für Effekt
    """
    card_cost = card_data.cost
    
    # Stelle sicher wir haben genug Steine zum Bezahlen
    # Gib immer 2 extra Steine für den Effekt
    total_needed = card_cost + 10
    
    player.stones = [None] * player.max_stone_slots
    
    # Füge verschiedene Steine hinzu
    if total_needed <= 4:
        game.add_stones(player, [1, 1, 1, 1])
    elif total_needed <= 10:
        game.add_stones(player, [1, 3, 6])
    else:
        game.add_stones(player, [6, 6, 3, 1])
    
    # Spezielle Setups je nach Effekt
    actions_str = str(card_data.effect_actions)
    
    # VP pro Kreatur im Tableau
    if "add_vp_per_creature" in actions_str and '"location": "tableau"' in actions_str:
        player.tableau = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),
            create_card_from_data(CARDS_BY_NAME["Wassergeist"]),
        ]
    
    # VP pro Kreatur auf Hand
    elif "add_vp_per_creature" in actions_str and '"location": "hand"' in actions_str:
        player.hand = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),
            create_card_from_data(CARDS_BY_NAME["Wassergeist"]),
            create_card_from_data(CARDS_BY_NAME["Luftgeist"]),
        ]
    
    # VP pro Kreatur mit cost_lte Filter
    elif "cost_lte" in actions_str:
        player.tableau = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),  # Kosten 1
            create_card_from_data(CARDS_BY_NAME["Inkubus"]),  # Kosten 2
            create_card_from_data(CARDS_BY_NAME["Hestia"]),  # Kosten 0
        ]
    
    # VP pro Element
    elif "add_vp_per_element" in actions_str:
        player.tableau = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),  # FIRE
            create_card_from_data(CARDS_BY_NAME["Wassergeist"]),  # WATER
            create_card_from_data(CARDS_BY_NAME["Luftgeist"]),  # AIR
        ]
    
    # VP pro ACTIVATION Kreaturen
    elif "has_timing" in actions_str and "ACTIVATION" in actions_str:
        player.tableau = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),  # ACTIVATION
            create_card_from_data(CARDS_BY_NAME["Wassergeist"]),  # ACTIVATION
            create_card_from_data(CARDS_BY_NAME["Inkubus"]),  # IMMEDIATE
        ]
    
    # Draw Karten
    elif "draw" in actions_str:
        game.deck = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),
            create_card_from_data(CARDS_BY_NAME["Wassergeist"]),
        ]
        player.hand = []

def format_stones(stones_info):
    """Formatiere Steine für Anzeige"""
    if not stones_info:
        return "[]"
    
    parts = []
    for stone in stones_info:
        if stone:
            base, value = stone
            if base == value:
                parts.append(f"[{base}]")
            else:
                parts.append(f"[{base}→{value}]")
        else:
            parts.append("[ ]")
    
    return " ".join(parts)

def test_random_card():
    """Teste eine zufällige Karte mit ECHTER Beschwörung"""
    
    # Wähle zufällige Karte
    card_data = random.choice(SIMPLE_CARDS)
    card = create_card_from_data(card_data)
    
    # Setup Game
    game = ValeGame(["Tester"])
    player = game.players[0]
    
    # Setup für diese Karte
    setup_for_card(game, player, card_data)
    
    # Karte auf Hand legen
    player.hand.append(card)
    
    # Speichere VORHER-Zustand
    vp_before = player.victory_points
    stones_before = player.get_stones_info()
    stone_value_before = player.get_stone_value()
    tableau_size_before = len(player.tableau)
    hand_size_before = len(player.hand)
    
    # Header
    print("\n" + "="*70)
    print(f"🎲 TESTE: {card.name} (Kosten: {card.cost})")
    print("="*70)
    print(f"Element: {card.element.value.upper()}")
    print(f"Timing: {card_data.timing.value.upper()}")
    if card_data.notes:
        print(f"Info: {card_data.notes}")
    print("-"*70)
    
    print("\n📊 VORHER (vor Beschwörung):")
    print(f"  VP: {vp_before}")
    print(f"  Steine: {format_stones(stones_before)} (Wert: {stone_value_before})")
    print(f"  Hand: {hand_size_before} Karten")
    print(f"  Tableau: {tableau_size_before} Karten")
    if tableau_size_before > 0:
        for c in player.tableau[:5]:
            timing_str = "ACTIVATION" if c.has_timing(EffectTiming.ACTIVATION) else "IMMEDIATE"
            print(f"    • {c.name} ({c.element.value}, ${c.cost}, {timing_str})")
    
    print(f"\n⚡ EFFEKT-ACTIONS:")
    for i, action in enumerate(card.effect_actions, 1):
        print(f"  {i}. {action['type']}")
        for key, value in action.items():
            if key != 'type':
                print(f"     {key}: {value}")
    
    # BESCHWÖRUNG
    print(f"\n🎯 BESCHWÖRUNG:")
    print(f"  Kosten: {card.cost}")
    
    # Wähle Steine zum Bezahlen
    stone_indices = []
    needed = card.cost
    current = 0
    
    for i, stone in enumerate(player.stones):
        if stone and current < needed:
            stone_indices.append(i)
            current += stone.value
            if current >= needed:
                break
    
    if current < needed:
        print(f"  ❌ FEHLER: Nicht genug Steine! Brauche {needed}, habe nur {current}")
        return card.name, False, "Nicht genug Steine"
    
    paid_stones = [player.stones[i] for i in stone_indices]
    print(f"  Bezahle mit: {', '.join(f'[{s.base_type}]={s.value}' for s in paid_stones)} = {current} Wert")
    
    # Timing beachten
    if card_data.timing == EffectTiming.IMMEDIATE:
        print(f"  → Effekt wird SOFORT beim Beschwören ausgeführt")
    elif card_data.timing == EffectTiming.ACTIVATION:
        print(f"  → Effekt wird in ACTIVATION-PHASE ausgeführt")
    
    # EXECUTE
    try:
        success = game.summon_card(player, card, stone_indices)
        if not success:
            print(f"  ❌ Beschwörung fehlgeschlagen")
            return card.name, False, "summon_card returned False"
        
        execution_success = True
        error_msg = None
    except Exception as e:
        execution_success = False
        error_msg = str(e)
        print(f"  ❌ FEHLER: {error_msg}")
    
    # Für ACTIVATION Karten: Aktivierungsphase simulieren
    if execution_success and card_data.timing == EffectTiming.ACTIVATION:
        print(f"\n⚡ ACTIVATION-PHASE:")
        print(f"  Aktiviere alle ACTIVATION-Effekte...")
        game.start_activation_phase()
    
    # NACHHER
    vp_after = player.victory_points
    stones_after = player.get_stones_info()
    stone_value_after = player.get_stone_value()
    tableau_size_after = len(player.tableau)
    hand_size_after = len(player.hand)
    
    print("\n📊 NACHHER (nach Beschwörung + Effekt):")
    
    if not execution_success:
        print(f"  ❌ FEHLER: {error_msg}")
    else:
        print(f"  VP: {vp_after}", end="")
        if vp_after != vp_before:
            print(f" ({vp_after - vp_before:+d})")
        else:
            print(" (keine Änderung)")
        
        print(f"  Steine: {format_stones(stones_after)} (Wert: {stone_value_after})")
        if stone_value_after != stone_value_before:
            print(f"          Differenz: {stone_value_after - stone_value_before:+d} (inkl. {-current} fürs Bezahlen)")
        
        print(f"  Hand: {hand_size_after} Karten (war {hand_size_before})")
        print(f"  Tableau: {tableau_size_after} Karten (war {tableau_size_before})")
        
        if tableau_size_after > tableau_size_before:
            print(f"  ✅ {card.name} erfolgreich beschworen!")
    
    print("="*70)
    
    return card.name, execution_success, error_msg

def save_feedback(card_name, feedback_text):
    """Speichere Feedback in Datei"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(FEEDBACK_FILE, 'a', encoding='utf-8') as f:
        f.write(f"\n{'='*70}\n")
        f.write(f"[{timestamp}] {card_name}\n")
        f.write(f"{'-'*70}\n")
        f.write(f"{feedback_text}\n")
        f.write(f"{'='*70}\n")
    
    print(f"\n✅ Feedback gespeichert in: {FEEDBACK_FILE}")

def main():
    """Hauptprogramm"""
    print("\n" + "🎮 "*20)
    print("VALE OF ETERNITY - KARTEN-TESTER V2")
    print("Mit echter Beschwörung und Kostenabzug!")
    print("🎮 "*20)
    
    # Lösche alte Feedback-Datei
    if os.path.exists(FEEDBACK_FILE):
        print(f"\n⚠️  Alte Feedback-Datei gefunden")
        overwrite = input("Löschen und neu starten? (j/n): ").lower()
        if overwrite == 'j':
            os.remove(FEEDBACK_FILE)
            print("✅ Gelöscht\n")
    
    # Header
    with open(FEEDBACK_FILE, 'a', encoding='utf-8') as f:
        f.write(f"VALE OF ETERNITY - TEST FEEDBACK V2\n")
        f.write(f"Gestartet: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"{'='*70}\n")
    
    tested_cards = []
    total_tests = 0
    issues_found = 0
    
    try:
        while True:
            # Teste Karte
            card_name, success, error = test_random_card()
            tested_cards.append(card_name)
            total_tests += 1
            
            # Frage Feedback
            print("\n❓ Ist das Ergebnis korrekt?")
            print("   j = Ja, alles OK")
            print("   n = Nein, Problem gefunden")
            print("   q = Test beenden")
            
            answer = input("\nDeine Antwort: ").lower().strip()
            
            if answer == 'q':
                break
            
            elif answer == 'n':
                issues_found += 1
                print("\n📝 Was ist das Problem?")
                feedback = input("> ").strip()
                
                if feedback:
                    if error:
                        feedback = f"FEHLER: {error}\n\nNotiz: {feedback}"
                    save_feedback(card_name, feedback)
                else:
                    print("⏭️  Übersprungen")
            
            elif answer == 'j':
                print("✅ OK\n")
            
            input("Drücke ENTER für nächste Karte...")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Abgebrochen (Ctrl+C)")
    
    # Zusammenfassung
    print("\n" + "="*70)
    print("ZUSAMMENFASSUNG")
    print("="*70)
    print(f"✅ Getestet: {total_tests} Karten")
    print(f"❌ Probleme: {issues_found}")
    print(f"📝 Feedback: {FEEDBACK_FILE}")
    print(f"\nKarten: {', '.join(tested_cards[:10])}")
    if len(tested_cards) > 10:
        print(f"... +{len(tested_cards)-10} weitere")
    print("="*70)

if __name__ == "__main__":
    main()
