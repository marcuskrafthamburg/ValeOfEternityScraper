"""
Vale of Eternity - Random Karten-Tester
Wählt zufällige Karten, zeigt Effekte, sammelt Feedback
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
        family=card_data.family,
        notes=card_data.notes
    )

def setup_game_for_card(card_data):
    """
    Erstelle automatisch sinnvolles Setup für Karte
    """
    game = ValeGame(["Tester"])
    player = game.players[0]
    
    # Basis-Setup: Immer ein paar Steine
    game.add_stones(player, [1, 3, 6])
    
    # Spezielle Setups basierend auf Karte
    
    # Wenn Karte VP pro Kreatur gibt
    if any("add_vp_per_creature" in str(action) for action in card_data.effect_actions):
        # Füge ein paar Test-Kreaturen hinzu
        test_creatures = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),  # Kosten 1
            create_card_from_data(CARDS_BY_NAME["Inkubus"]),  # Kosten 2
            create_card_from_data(CARDS_BY_NAME["Hestia"]),  # Kosten 0
        ]
        player.tableau.extend(test_creatures)
    
    # Wenn Karte VP pro Stein gibt
    if any("add_vp_per_stone" in str(action) for action in card_data.effect_actions):
        # Stelle sicher dass passende Steine da sind
        player.stones = [None, None, None, None]
        game.add_stones(player, [3, 3, 6])
    
    # Wenn Karte Steine transformiert/swapped
    if any("swap" in str(action) or "transform" in str(action) for action in card_data.effect_actions):
        # Mix aus verschiedenen Steinen
        player.stones = [None, None, None, None]
        game.add_stones(player, [1, 1, 3, 6])
    
    # Wenn Karte alle Steine für VP ablegt
    if any("clear_all_stones" in str(action) for action in card_data.effect_actions):
        player.stones = [None, None, None, None]
        game.add_stones(player, [6, 6, 3])
    
    # Wenn Karte Slots erweitert
    if any("expand_stone_slots" in str(action) for action in card_data.effect_actions):
        player.stones = [None, None, None, None]
        player.max_stone_slots = 4
    
    # Wenn Karte Stone Modifier setzt
    if any("add_stone_modifier" in str(action) for action in card_data.effect_actions):
        player.stone_modifiers = {}
    
    # Wenn Karte VP pro Element gibt
    if any("add_vp_per_element" in str(action) for action in card_data.effect_actions):
        # Verschiedene Elemente im Tableau
        player.tableau = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),  # FIRE
            create_card_from_data(CARDS_BY_NAME["Wassergeist"]),  # WATER
            create_card_from_data(CARDS_BY_NAME["Qilin"]),  # AIR
        ]
    
    # Wenn Karte draw macht
    if any("draw" in str(action) for action in card_data.effect_actions):
        # Fülle Deck
        game.deck = [
            create_card_from_data(CARDS_BY_NAME["Salamander"]),
            create_card_from_data(CARDS_BY_NAME["Wassergeist"]),
            create_card_from_data(CARDS_BY_NAME["Luftgeist"]),
        ]
        player.hand = []
    
    # Wenn Karte Steine pro Kreatur gibt
    if any("add_stones_per" in str(action) for action in card_data.effect_actions):
        # Füge passende Kreaturen hinzu
        if "element" in str(card_data.effect_actions):
            # Verschiedene Elemente
            player.tableau = [
                create_card_from_data(CARDS_BY_NAME["Salamander"]),
                create_card_from_data(CARDS_BY_NAME["Wassergeist"]),
                create_card_from_data(CARDS_BY_NAME["Luftgeist"]),
            ]
        else:
            # Einfach ein paar Kreaturen
            player.tableau = [
                create_card_from_data(CARDS_BY_NAME["Salamander"]),
                create_card_from_data(CARDS_BY_NAME["Inkubus"]),
            ]
    
    return game, player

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
    """Teste eine zufällige Karte"""
    
    # Wähle zufällige Karte
    card_data = random.choice(SIMPLE_CARDS)
    card = create_card_from_data(card_data)
    
    # Setup
    game, player = setup_game_for_card(card_data)
    
    # Speichere VORHER-Zustand
    vp_before = player.victory_points
    stones_before = player.get_stones_info()
    stone_value_before = player.get_stone_value()
    tableau_size_before = len(player.tableau)
    hand_size_before = len(player.hand)
    max_slots_before = player.max_stone_slots
    modifiers_before = dict(player.stone_modifiers)
    
    # Zeige Setup
    print("\n" + "="*70)
    print(f"🎲 TESTE: {card.name}")
    print("="*70)
    print(f"Element: {card.element.value.upper()} | Kosten: {card.cost} | Family: {card.family}")
    print(f"Timing: {card_data.timing.value}")
    if card_data.notes:
        print(f"Info: {card_data.notes}")
    print("-"*70)
    
    print("\n📊 VORHER:")
    print(f"  VP: {vp_before}")
    print(f"  Steine: {format_stones(stones_before)} (Wert: {stone_value_before})")
    print(f"  Tableau: {tableau_size_before} Karten")
    if tableau_size_before > 0:
        for c in player.tableau[:5]:  # Max 5 anzeigen
            print(f"    • {c.name} ({c.element.value}, ${c.cost})")
        if tableau_size_before > 5:
            print(f"    ... und {tableau_size_before - 5} weitere")
    print(f"  Hand: {hand_size_before} Karten")
    print(f"  Stein-Slots: {max_slots_before}")
    if modifiers_before:
        print(f"  Modifiers: {modifiers_before}")
    
    print("\n⚡ EFFEKT:")
    for i, action in enumerate(card.effect_actions, 1):
        print(f"  {i}. {action['type']}")
        for key, value in action.items():
            if key != 'type':
                print(f"     - {key}: {value}")
    
    # EFFEKT AUSFÜHREN
    try:
        game.execute_card_actions(player, card.effect_actions)
        execution_success = True
        error_msg = None
    except Exception as e:
        execution_success = False
        error_msg = str(e)
    
    # Zeige NACHHER-Zustand
    vp_after = player.victory_points
    stones_after = player.get_stones_info()
    stone_value_after = player.get_stone_value()
    tableau_size_after = len(player.tableau)
    hand_size_after = len(player.hand)
    max_slots_after = player.max_stone_slots
    modifiers_after = dict(player.stone_modifiers)
    
    print("\n📊 NACHHER:")
    
    if not execution_success:
        print(f"  ❌ FEHLER: {error_msg}")
    else:
        print(f"  VP: {vp_after} ", end="")
        if vp_after != vp_before:
            print(f"({vp_after - vp_before:+d})")
        else:
            print("(keine Änderung)")
        
        print(f"  Steine: {format_stones(stones_after)} (Wert: {stone_value_after})")
        if stone_value_after != stone_value_before:
            print(f"          Wert-Differenz: {stone_value_after - stone_value_before:+d}")
        
        print(f"  Tableau: {tableau_size_after} Karten")
        print(f"  Hand: {hand_size_after} Karten")
        print(f"  Stein-Slots: {max_slots_after}")
        
        if modifiers_after != modifiers_before:
            print(f"  Modifiers: {modifiers_after}")
    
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
    print("VALE OF ETERNITY - RANDOM KARTEN-TESTER")
    print("🎮 "*20)
    print("\nDieses Tool testet zufällige Karten und sammelt dein Feedback.")
    print("Drücke ENTER für die nächste Karte, 'q' zum Beenden.\n")
    
    # Lösche alte Feedback-Datei oder erstelle Header
    if os.path.exists(FEEDBACK_FILE):
        print(f"⚠️  Alte Feedback-Datei gefunden: {FEEDBACK_FILE}")
        overwrite = input("Löschen und neu starten? (j/n): ").lower()
        if overwrite == 'j':
            os.remove(FEEDBACK_FILE)
            print("✅ Alte Datei gelöscht.\n")
    
    # Erstelle Header
    with open(FEEDBACK_FILE, 'a', encoding='utf-8') as f:
        f.write(f"VALE OF ETERNITY - TEST FEEDBACK\n")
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
                print("\n📝 Was ist das Problem? (Beschreibe was falsch ist)")
                print("   (Drücke ENTER ohne Text um zu überspringen)")
                feedback = input("\n> ").strip()
                
                if feedback:
                    if error:
                        feedback = f"FEHLER: {error}\n\nDeine Notiz: {feedback}"
                    save_feedback(card_name, feedback)
                else:
                    print("⏭️  Übersprungen (kein Feedback eingegeben)")
            
            elif answer == 'j':
                print("✅ OK, nächste Karte...\n")
            
            else:
                print("⚠️  Ungültige Eingabe, überspringe...")
            
            input("\nDrücke ENTER für nächste Karte...")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Test abgebrochen (Ctrl+C)")
    
    # Zusammenfassung
    print("\n" + "="*70)
    print("TEST-ZUSAMMENFASSUNG")
    print("="*70)
    print(f"✅ Getestete Karten: {total_tests}")
    print(f"❌ Probleme gefunden: {issues_found}")
    print(f"📝 Feedback gespeichert in: {FEEDBACK_FILE}")
    print(f"\nGetestete Karten: {', '.join(tested_cards[:10])}")
    if len(tested_cards) > 10:
        print(f"... und {len(tested_cards) - 10} weitere")
    print("="*70)
    
    if issues_found > 0:
        print(f"\n💡 Zeige mir die Datei '{FEEDBACK_FILE}' und ich fixe die Bugs!")

if __name__ == "__main__":
    main()
