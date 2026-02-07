"""
Vale of Eternity - Card Effects
NUR komplexe Karteneffekte mit Decision-System

Bereinigte Version: Redundante Funktionen entfernt
Stand: 2025-11-08
"""

from typing import List
from vale_game_final import ValeGame, Player, Decision
from vale_cards_database import CardData, Element, EffectTiming

# ===== HILFSFUNKTIONEN =====

def draw_card(game: ValeGame, player: Player, count: int = 1):
    """Ziehe Karten vom Deck"""
    for _ in range(count):
        if game.deck:
            card = game.deck.pop()
            player.hand.append(card)

def recall_card(game: ValeGame, player: Player, card: CardData):
    """Rufe Karte aus Auslage zurueck auf Hand"""
    if card in player.tableau:
        player.tableau.remove(card)
        player.hand.append(card)

# ===== TIMING-SPEZIFISCHE FUNKTIONEN FÜR KARTEN MIT MEHREREN TIMINGS =====

def effect_wichtel(game: ValeGame, player: Player):
    """Wichtel ACTIVATION: Zurückrufen (IMMEDIATE wird über effect_actions gehandhabt)"""
    wichtel = next((c for c in player.tableau if c.name == "Wichtel"), None)
    if wichtel:
        recall_card(game, player, wichtel)

def effect_undine(game: ValeGame, player: Player):
    """Undine ACTIVATION: Zurückrufen (IMMEDIATE wird über effect_actions gehandhabt)"""
    undine = next((c for c in player.tableau if c.name == "Undine"), None)
    if undine:
        recall_card(game, player, undine)

def effect_schlammiger_schleim(game: ValeGame, player: Player):
    """Schlammiger Schleim ACTIVATION: Zurückrufen (IMMEDIATE wird über effect_actions gehandhabt)"""
    schleim = next((c for c in player.tableau if c.name == "Schlammiger Schleim"), None)
    if schleim:
        recall_card(game, player, schleim)

def effect_luftgeist(game: ValeGame, player: Player):
    """Luftgeist ACTIVATION: Zurückrufen (IMMEDIATE wird über effect_actions gehandhabt)"""
    luftgeist = next((c for c in player.tableau if c.name == "Luftgeist"), None)
    if luftgeist:
        recall_card(game, player, luftgeist)

# ===== CAN_EXECUTE FUNKTIONEN =====

def can_execute_wassergeist(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Wassergeist braucht mindestens 1x[3]"""
    return any(stone and stone.base_type == 3 for stone in player.stones)

def can_execute_medusa(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Medusa braucht mindestens 1 Karte auf Hand"""
    return len(player.hand) > 0

def can_execute_schneckenmaid(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Schneckenmaid braucht mindestens 1x[3] oder 1x[6]"""
    has_3 = any(stone and stone.base_type == 3 for stone in player.stones)
    has_6 = any(stone and stone.base_type == 6 for stone in player.stones)
    return has_3 or has_6

def can_execute_charybdis(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Charybdis braucht mindestens 1x[3]"""
    return any(stone and stone.base_type == 3 for stone in player.stones)

def can_execute_brennender_schaedel(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Brennender Schaedel braucht mindestens 1x[1]"""
    return any(stone and stone.base_type == 1 for stone in player.stones)

def can_execute_boulder(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Boulder braucht mindestens 1 Person (inkl. selbst) mit [AIR]-Kreatur"""
    for p in game.players:
        if any(card.element == Element.AIR for card in p.tableau):
            return True
    return False

def can_execute_gust(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Gust braucht mindestens 1 Person (inkl. selbst) mit [EARTH]-Kreatur"""
    for p in game.players:
        if any(card.element == Element.EARTH for card in p.tableau):
            return True
    return False

def can_execute_ember(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Ember braucht mindestens 1 Person (inkl. selbst) mit [WATER]-Kreatur"""
    for p in game.players:
        if any(card.element == Element.WATER for card in p.tableau):
            return True
    return False

def can_execute_marina(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Marina braucht mindestens 1 Person (inkl. selbst) mit [FIRE]-Kreatur"""
    for p in game.players:
        if any(card.element == Element.FIRE for card in p.tableau):
            return True
    return False

def can_execute_leviathan(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Leviathan braucht mindestens 1 Person (inkl. selbst) mit [DRAGON]-Kreatur"""
    for p in game.players:
        if any(card.element == Element.DRAGON for card in p.tableau):
            return True
    return False

def can_execute_waldgeist(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Waldgeist braucht mindestens 1 Karte auf Hand"""
    return len(player.hand) > 0

def can_execute_asmodeus(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Asmodeus braucht mindestens 1 Kreatur mit IMMEDIATE und Kosten Ã¢â€°Â¤2"""
    return any(c.has_timing(EffectTiming.IMMEDIATE) and c.cost <= 2 and c.name != "Asmodeus" 
               for c in player.tableau)

def can_execute_mimik(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Mimik braucht mindestens 1 [EARTH]-Kreatur im Discard"""
    return any(c.element == Element.EARTH for c in game.discard)

def can_execute_junger_waldgeist(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Junger Waldgeist braucht: 2 Karten auf Hand + 1 freien Tableau-Slot"""
    return len(player.hand) >= 2 and len(player.tableau) < player.max_tableau_size

def can_execute_drachenei(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Drachenei braucht: 1 Dragon auf Hand + 1 freien Tableau-Slot"""
    has_dragon = any(c.element == Element.DRAGON for c in player.hand)
    has_space = len(player.tableau) < player.max_tableau_size
    return has_dragon and has_space

def can_execute_aeris(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Aeris braucht: mindestens 1 andere Kreatur im Tableau"""
    return any(c.name != "Aeris" for c in player.tableau)

def can_execute_erhabener_djinn(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Erhabener Djinn braucht: mindestens 1 andere ACTIVATION-Kreatur im Tableau"""
    return any(c.has_timing(EffectTiming.ACTIVATION) and c.name != "Erhabener Djinn" 
               for c in player.tableau)

# ===== KOMPLEXE KARTENEFFEKTE (32 Karten) =====

# --- FEUER (4 komplexe) ---

def effect_sukkubus(game: ValeGame, player: Player):
    """Sukkubus (Kosten 0, IMMEDIATE): Hat du Kreaturen mit Kosten 1,2,3,4 -> 10 VP"""
    costs_in_tableau = set(card.cost for card in player.tableau)
    if 1 in costs_in_tableau and 2 in costs_in_tableau and 3 in costs_in_tableau and 4 in costs_in_tableau:
        player.victory_points += 10

def effect_phoenix(game: ValeGame, player: Player):
    """Phoenix (Kosten 3, PERSISTENT): Event-System"""
    # Wird durch Event-System in vale_game_final.py behandelt
    pass

def effect_asmodeus(game: ValeGame, player: Player):
    """Asmodeus (Kosten 4, ACTIVATION): Zurueckrufen: 1 Kreatur mit IMMEDIATE und Kosten Ã¢â€°Â¤2"""
    eligible = [c for c in player.tableau 
                if c.has_timing(EffectTiming.IMMEDIATE) and c.cost <= 2 and c.name != "Asmodeus"]
    
    if not eligible:
        return
    
    def apply_choice(choices: List[int]):
        card = eligible[choices[0]]
        recall_card(game, player, card)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 Kreatur zum Zurueckrufen (IMMEDIATE, Kosten Ã¢â€°Â¤2)",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_balog(game: ValeGame, player: Player):
    """Balog (Kosten 4, ACTIVATION): Zurueckrufen: 1 [FIRE]-Kreatur mit IMMEDIATE"""
    eligible = [c for c in player.tableau 
                if c.element == Element.FIRE and c.has_timing(EffectTiming.IMMEDIATE)]
    if eligible:
        card_to_recall = eligible[0]
        recall_card(game, player, card_to_recall)

# --- WASSER (5 komplexe) ---

def effect_hae_tae(game: ValeGame, player: Player):
    """Hae Tae (Kosten 3, PERSISTENT): [3]<->[6] Swap"""
    # Wird durch apply_stone_modifiers() behandelt
    pass

def effect_hydra(game: ValeGame, player: Player):
    """Hydra (Kosten 4, IMMEDIATE): Waehle 2 von 4 Optionen - SEQUENZIELL"""
    
    all_options = [
        {"name": "Erhalte [6]", "action": "get_6"},
        {"name": "Ziehe 1 Kreatur", "action": "draw"},
        {"name": "Erhalte [3], [3]", "action": "get_3_3"},
        {"name": "Erhalte 4 VP", "action": "get_vp"}
    ]
    
    # ERSTE Entscheidung
    def after_first_choice(choices: List[int]):
        first_choice = choices[0]
        
        # Fuehre erste Option aus und ZEIGE Ergebnis
        if first_choice == 0:
            player.add_stones([6])
            print("   >> Du erhaeltst [6]")
        elif first_choice == 1:
            if game.deck:
                card = game.deck.pop()
                player.hand.append(card)
                print(f"   >> Du ziehst: {card.name}")  # âœ… SICHTBAR!
            else:
                print("   >> Deck ist leer!")
        elif first_choice == 2:
            player.add_stones([3, 3])
            print("   >> Du erhaeltst [3], [3]")
        elif first_choice == 3:
            player.victory_points += 4
            print("   >> Du erhaeltst 4 VP")
        
        print()  # Leerzeile vor 2. Entscheidung
        
        # ZWEITE Entscheidung (ohne erste Option)
        remaining_options = [opt for i, opt in enumerate(all_options) if i != first_choice]
        
        def after_second_choice(choices2: List[int]):
            # Map zurÃ¼ck zum original index
            remaining_indices = [i for i in range(len(all_options)) if i != first_choice]
            second_choice = remaining_indices[choices2[0]]
            
            # Fuehre zweite Option aus und ZEIGE Ergebnis
            if second_choice == 0:
                player.add_stones([6])
                print("   >> Du erhaeltst [6]")
            elif second_choice == 1:
                if game.deck:
                    card = game.deck.pop()
                    player.hand.append(card)
                    print(f"   >> Du ziehst: {card.name}")
                else:
                    print("   >> Deck ist leer!")
            elif second_choice == 2:
                player.add_stones([3, 3])
                print("   >> Du erhaeltst [3], [3]")
            elif second_choice == 3:
                player.victory_points += 4
                print("   >> Du erhaeltst 4 VP")
            
            print()  # Leerzeile nach Hydra
        
        decision2 = Decision(
            decision_type="choose_options",
            prompt="Hydra - Waehle 2. Option",
            options=remaining_options,
            min_choices=1,
            max_choices=1,
            player_id=player.id
        )
        game.request_decision(decision2, after_second_choice)
    
    decision1 = Decision(
        decision_type="choose_options",
        prompt="Hydra - Waehle 1. Option (von 4)",
        options=all_options,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_first_choice)

def effect_kappa(game: ValeGame, player: Player):
    """Kappa (Kosten 1, PERSISTENT): Event-System"""
    # Wird durch Event-System behandelt
    pass

def effect_schneckenmaid(game: ValeGame, player: Player):
    """Schneckenmaid (Kosten 3, ACTIVATION): Tausche [3]<->[6] oder [6]->3x[3]"""
    
    has_3 = any(stone and stone.value == 3 for stone in player.stones)
    has_6 = any(stone and stone.value == 6 for stone in player.stones)
    
    options = []
    if has_3:
        options.append({"name": "Tausche 1x[3] gegen 1x[6]", "action": "3_to_6"})
    if has_6:
        options.append({"name": "Tausche 1x[6] gegen 3x[3]", "action": "6_to_3"})
    
    if not options:
        return
    
    def apply_choice(choices: List[int]):
        choice = choices[0]
        option = options[choice]
        
        if option["action"] == "3_to_6":
            for stone in player.stones:
                if stone and stone.value == 3:
                    stone.value = 6
                    break
        elif option["action"] == "6_to_3":
            for i, stone in enumerate(player.stones):
                if stone and stone.value == 6:
                    player.stones[i] = None
                    player.add_stones([3, 3, 3])
                    break
    
    decision = Decision(
        decision_type="choose_options",
        prompt="Waehle einen Tausch",
        options=options,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_triton(game: ValeGame, player: Player):
    """Triton (Kosten 4, PERSISTENT): Event-System"""
    # Wird durch Event-System behandelt
    pass

def effect_leviathan(game: ValeGame, player: Player):
    """Leviathan (Kosten 4, IMMEDIATE): Erhalte 7 VP. Waehle 1 Person, die 1 DRAGON ablegt"""
    player.victory_points += 7
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.DRAGON for c in p.tableau)]
    
    if not eligible_players:
        print("   Leviathan: Niemand hat [DRAGON]-Kreaturen zum Ablegen.")
        return
    
    def after_player_choice(player_choices: List[int]):
        target_player = eligible_players[player_choices[0]]
        dragon_cards = [c for c in target_player.tableau if c.element == Element.DRAGON]
        
        def after_card_choice(card_choices: List[int]):
            card = dragon_cards[card_choices[0]]
            target_player.tableau.remove(card)
            game.discard.append(card)
        
        decision2 = Decision(
            decision_type="choose_card",
            prompt=f"{target_player.name} waehlt 1 [DRAGON]-Kreatur zum Ablegen",
            options=dragon_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="Waehle 1 Person die 1 [DRAGON]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

# --- ERDE (9 komplexe) ---

def effect_goblin(game: ValeGame, player: Player):
    """Goblin (Kosten 1, ACTIVATION): Waehle 1 Person die 1 VP verliert. Du erhaeltst 1 VP"""
    
    eligible_players = [p for p in game.players if p.victory_points > 0]
    
    if not eligible_players:
        print("   Gust: Niemand hat [EARTH]-Kreaturen zum Ablegen.")
        return
    
    def apply_choice(choices: List[int]):
        target = eligible_players[choices[0]]
        target.victory_points -= 1
        player.victory_points += 1
    
    decision = Decision(
        decision_type="choose_player",
        prompt="Waehle 1 Person die 1 VP verliert",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_troll(game: ValeGame, player: Player):
    """Troll (Kosten 3, ACTIVATION): Falls du mindestens 1x[6] hast, erhalte 3 VP"""
    has_6 = any(stone and stone.value == 6 for stone in player.stones)
    if has_6:
        player.victory_points += 3

def effect_junger_waldgeist(game: ValeGame, player: Player):
    """Junger Waldgeist (Kosten 0, IMMEDIATE): Lege 1 Kreatur ab und beschwoere 1 kostenlos"""
    
    if len(player.hand) < 2:
        return
    
    cards_to_discard = player.hand.copy()
    
    def after_discard(discard_choices: List[int]):
        card_to_discard = cards_to_discard[discard_choices[0]]
        player.hand.remove(card_to_discard)
        game.discard.append(card_to_discard)
        
        remaining_hand = player.hand.copy()
        
        def after_summon(summon_choices: List[int]):
            card_to_summon = remaining_hand[summon_choices[0]]
            player.hand.remove(card_to_summon)
            player.tableau.append(card_to_summon)
            
            if card_to_summon.has_timing(EffectTiming.IMMEDIATE):
                if card_to_summon.effect_function:
                    card_to_summon.effect_function(game, player)
        
        decision2 = Decision(
            decision_type="choose_card",
            prompt="Waehle 1 Karte zum kostenlosen Beschwoeren",
            options=remaining_hand,
            min_choices=1,
            max_choices=1,
            player_id=player.id
        )
        game.request_decision(decision2, after_summon)
    
    decision1 = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 Karte zum Ablegen",
        options=cards_to_discard,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_discard)

def effect_wasserspeier(game: ValeGame, player: Player):
    """Wasserspeier (Kosten 2, PERSISTENT): Event-System"""
    # Wird durch Event-System behandelt
    pass

def effect_goblinsoldat(game: ValeGame, player: Player):
    """Goblinsoldat (Kosten 4, ACTIVATION): Hat 1 andere Person mehr VP -> +4 VP. Sonst -> -4 VP"""
    other_players = [p for p in game.players if p.id != player.id]
    if any(p.victory_points > player.victory_points for p in other_players):
        player.victory_points += 4
    else:
        player.victory_points = max(0, player.victory_points - 4)

def effect_mimik(game: ValeGame, player: Player):
    """Mimik (Kosten 6, ACTIVATION): Nimm 1 [EARTH]-Kreatur vom Ablagestapel auf Hand"""
    earth_cards = [c for c in game.discard if c.element == Element.EARTH]
    
    if not earth_cards:
        return
    
    def apply_choice(choices: List[int]):
        card = earth_cards[choices[0]]
        game.discard.remove(card)
        player.hand.append(card)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 EARTH-Kreatur vom Ablagestapel",
        options=earth_cards,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_zerberus(game: ValeGame, player: Player):
    """Zerberus (Kosten 5, IMMEDIATE): Lege bis zu 3 Kreaturen aus deiner Auslage ab"""
    
    if len(player.tableau) <= 1:
        return
    
    other_creatures = [c for c in player.tableau if c.name != "Zerberus"]
    
    def apply_choices(choices: List[int]):
        for idx in sorted(choices, reverse=True):
            card = other_creatures[idx]
            player.tableau.remove(card)
            game.discard.append(card)
    
    decision = Decision(
        decision_type="choose_cards",
        prompt="Waehle bis zu 3 Kreaturen zum Ablegen",
        options=other_creatures,
        min_choices=0,
        max_choices=min(3, len(other_creatures)),
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choices)

def effect_basilisk(game: ValeGame, player: Player):
    """Basilisk (Kosten 3, ACTIVATION): Verliere 0/1/2 VP, erhalte [1]/[3]/[6]"""
    
    options = [
        {"name": "Verliere 0 VP, erhalte [1]", "vp_cost": 0, "stone": 1},
        {"name": "Verliere 1 VP, erhalte [3]", "vp_cost": 1, "stone": 3},
        {"name": "Verliere 2 VP, erhalte [6]", "vp_cost": 2, "stone": 6}
    ]
    
    available_options = [opt for opt in options if player.victory_points >= opt["vp_cost"]]
    
    if not available_options:
        return
    
    def apply_choice(choices: List[int]):
        option = available_options[choices[0]]
        player.victory_points -= option["vp_cost"]
        player.add_stones([option["stone"]])
    
    decision = Decision(
        decision_type="choose_options",
        prompt="Waehle VP-Stein Tausch",
        options=available_options,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_medusa(game: ValeGame, player: Player):
    """Medusa (Kosten 4, ACTIVATION): Lege 1 Kreatur von Hand ab, erhalte [6]"""
    if not player.hand:
        return
    
    def apply_choice(choices: List[int]):
        card = player.hand[choices[0]]
        player.hand.remove(card)
        game.discard.append(card)
        player.add_stones([6])
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 Karte von deiner Hand zum Ablegen",
        options=player.hand,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_waldgeist(game: ValeGame, player: Player):
    """Waldgeist (Kosten 2, IMMEDIATE): Lege 1 Kreatur ab, erhalte VP = Kosten"""
    if not player.hand:
        return
    
    def apply_choice(choices: List[int]):
        card = player.hand[choices[0]]
        vp_gain = card.cost
        player.hand.remove(card)
        game.discard.append(card)
        player.victory_points += vp_gain
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 Karte von deiner Hand zum Ablegen",
        options=player.hand,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

# --- LUFT (5 komplexe) ---

def effect_erhabener_djinn(game: ValeGame, player: Player):
    """Erhabener Djinn (Kosten 5, ACTIVATION): Kopiere ACTIVATION von 1 anderen Kreatur"""
    
    eligible = [c for c in player.tableau 
                if c.has_timing(EffectTiming.ACTIVATION) and c.name != "Erhabener Djinn"]
    
    if not eligible:
        return
    
    def apply_choice(choices: List[int]):
        card = eligible[choices[0]]
        if card.effect_function:
            card.effect_function(game, player)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 Kreatur deren ACTIVATION-Effekt du kopieren moechtest",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_odin(game: ValeGame, player: Player):
    """Odin (Kosten 6, ACTIVATION): <6 Karten: 2 VP, sonst [6]"""
    if len(player.hand) < 6:
        player.victory_points += 2
    else:
        player.add_stones([6])

def effect_djinn(game: ValeGame, player: Player):
    """Djinn (Kosten 4, IMMEDIATE): Aktiviere alle ACTIVATION-Effekte"""
    for card in player.tableau:
        if card.has_timing(EffectTiming.ACTIVATION) and card.effect_function:
            card.effect_function(game, player)

def effect_harpyie(game: ValeGame, player: Player):
    """Harpyie (Kosten 3, ACTIVATION): Gleich viele Karten Hand=Auslage -> 3 VP"""
    if len(player.hand) == len(player.tableau):
        player.victory_points += 3

def effect_nessie(game: ValeGame, player: Player):
    """Nessie (Kosten 2, ACTIVATION): Hast du keine DRAGON-Kreatur, erhalte 2 VP"""
    has_dragon = any(card.element == Element.DRAGON for card in player.tableau)
    if not has_dragon:
        player.victory_points += 2

# --- DRACHEN (9 komplexe) ---

def effect_gust(game: ValeGame, player: Player):
    """Gust (Kosten 8, IMMEDIATE): Erhalte 8 VP. Waehle 1 Person, die 1 EARTH ablegt"""
    player.victory_points += 8
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.EARTH for c in p.tableau)]
    
    if not eligible_players:
        print("   Marina: Niemand hat [FIRE]-Kreaturen zum Ablegen.")
        return
    
    def after_player_choice(player_choices: List[int]):
        target_player = eligible_players[player_choices[0]]
        earth_cards = [c for c in target_player.tableau if c.element == Element.EARTH]
        
        def after_card_choice(card_choices: List[int]):
            card = earth_cards[card_choices[0]]
            target_player.tableau.remove(card)
            game.discard.append(card)
        
        decision2 = Decision(
            decision_type="choose_card",
            prompt=f"{target_player.name} waehlt 1 [EARTH]-Kreatur zum Ablegen",
            options=earth_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="Waehle 1 Person die 1 [EARTH]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_ember(game: ValeGame, player: Player):
    """Ember (Kosten 7, IMMEDIATE): Erhalte 7 VP. Waehle 1 Person, die 1 WATER ablegt"""
    player.victory_points += 7
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.WATER for c in p.tableau)]
    
    if not eligible_players:
        print("   Ember: Niemand hat [WASSER]-Kreaturen zum Ablegen.")
        return
    
    def after_player_choice(player_choices: List[int]):
        target_player = eligible_players[player_choices[0]]
        water_cards = [c for c in target_player.tableau if c.element == Element.WATER]
        
        def after_card_choice(card_choices: List[int]):
            card = water_cards[card_choices[0]]
            target_player.tableau.remove(card)
            game.discard.append(card)
        
        decision2 = Decision(
            decision_type="choose_card",
            prompt=f"{target_player.name} waehlt 1 [WATER]-Kreatur zum Ablegen",
            options=water_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="Waehle 1 Person die 1 [WATER]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_drachenei(game: ValeGame, player: Player):
    """Drachenei (Kosten 3, IMMEDIATE): Wirf ab und beschwoere 1 DRAGON kostenlos"""
    
    dragons = [c for c in player.hand if c.element == Element.DRAGON]
    
    if not dragons:
        return
    
    if len(player.tableau) >= player.max_tableau_size:
        return
    
    def apply_choice(choices: List[int]):
        dragon = dragons[choices[0]]
        
        drachenei = next((c for c in player.tableau if c.name == "Drachenei"), None)
        if drachenei:
            player.tableau.remove(drachenei)
            game.discard.append(drachenei)
        
        player.hand.remove(dragon)
        player.tableau.append(dragon)
        
        if dragon.has_timing(EffectTiming.IMMEDIATE):
            if dragon.effect_function:
                dragon.effect_function(game, player)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 DRAGON zum kostenlosen Beschwoeren",
        options=dragons,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_scorch(game: ValeGame, player: Player):
    """Scorch (Kosten 9, IMMEDIATE): Kopiere IMMEDIATE von 1 anderen Kreatur"""
    
    eligible = [c for c in player.tableau 
                if c.has_timing(EffectTiming.IMMEDIATE) and c.name != "Scorch"]
    
    if not eligible:
        print("   Scorch: Keine anderen IMMEDIATE-Kreaturen im Tableau.")
        return
    
    def apply_choice(choices: List[int]):
        card = eligible[choices[0]]
        print(f"   >> Kopiere Effekt von {card.name}")
        # FÃ¼hre IMMEDIATE Effekt aus (egal ob effect_function oder effect_actions)
        game.execute_card_effect(card, player, EffectTiming.IMMEDIATE)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 Kreatur deren IMMEDIATE-Effekt du kopieren moechtest",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_marina(game: ValeGame, player: Player):
    """Marina (Kosten 7, IMMEDIATE): Erhalte 7 VP. Waehle 1 Person, die 1 FIRE ablegt"""
    player.victory_points += 7
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.FIRE for c in p.tableau)]
    
    if not eligible_players:
        print("   Boulder: Niemand hat [AIR]-Kreaturen zum Ablegen.")
        return
    
    def after_player_choice(player_choices: List[int]):
        target_player = eligible_players[player_choices[0]]
        fire_cards = [c for c in target_player.tableau if c.element == Element.FIRE]
        
        def after_card_choice(card_choices: List[int]):
            card = fire_cards[card_choices[0]]
            target_player.tableau.remove(card)
            game.discard.append(card)
        
        decision2 = Decision(
            decision_type="choose_card",
            prompt=f"{target_player.name} waehlt 1 [FIRE]-Kreatur zum Ablegen",
            options=fire_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="Waehle 1 Person die 1 [FIRE]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_boulder(game: ValeGame, player: Player):
    """Boulder (Kosten 8, IMMEDIATE): Erhalte 8 VP. Waehle 1 Person, die 1 AIR ablegt"""
    player.victory_points += 8
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.AIR for c in p.tableau)]
    
    if not eligible_players:
        return
    
    def after_player_choice(player_choices: List[int]):
        target_player = eligible_players[player_choices[0]]
        air_cards = [c for c in target_player.tableau if c.element == Element.AIR]
        
        def after_card_choice(card_choices: List[int]):
            card = air_cards[card_choices[0]]
            target_player.tableau.remove(card)
            game.discard.append(card)
        
        decision2 = Decision(
            decision_type="choose_card",
            prompt=f"{target_player.name} waehlt 1 [AIR]-Kreatur zum Ablegen",
            options=air_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="Waehle 1 Person die 1 [AIR]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_aeris(game: ValeGame, player: Player):
    """Aeris (Kosten 9, IMMEDIATE): Zurueckrufen: 1 andere Kreatur. Erhalte VP = Kosten"""
    
    eligible = [c for c in player.tableau if c.name != "Aeris"]
    
    if not eligible:
        return
    
    def apply_choice(choices: List[int]):
        card = eligible[choices[0]]
        vp_gain = card.cost
        
        recall_card(game, player, card)
        player.victory_points += vp_gain
    
    decision = Decision(
        decision_type="choose_card",
        prompt="Waehle 1 Kreatur zum Zurueckrufen (erhaeltst VP = Kosten)",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

# ===== CARD_EFFECTS MAPPING =====

CARD_EFFECTS = {
    # TIMING-SPEZIFISCHE FUNKTIONEN (Karten mit IMMEDIATE + ACTIVATION)
    "effect_wichtel": effect_wichtel,
    "effect_undine": effect_undine,
    "effect_schlammiger_schleim": effect_schlammiger_schleim,
    "effect_luftgeist": effect_luftgeist,
    
    # FEUER (4)
    "effect_sukkubus": effect_sukkubus,
    "effect_phoenix": effect_phoenix,
    "effect_asmodeus": effect_asmodeus,
    "effect_balog": effect_balog,
    
    # WASSER (5)
    "effect_hae_tae": effect_hae_tae,
    "effect_hydra": effect_hydra,
    "effect_kappa": effect_kappa,
    "effect_schneckenmaid": effect_schneckenmaid,
    "effect_triton": effect_triton,
    "effect_leviathan": effect_leviathan,
    
    # ERDE (9)
    "effect_goblin": effect_goblin,
    "effect_troll": effect_troll,
    "effect_junger_waldgeist": effect_junger_waldgeist,
    "effect_wasserspeier": effect_wasserspeier,
    "effect_goblinsoldat": effect_goblinsoldat,
    "effect_mimik": effect_mimik,
    "effect_zerberus": effect_zerberus,
    "effect_basilisk": effect_basilisk,
    "effect_medusa": effect_medusa,
    "effect_waldgeist": effect_waldgeist,
    
    # LUFT (5)
    "effect_erhabener_djinn": effect_erhabener_djinn,
    "effect_odin": effect_odin,
    "effect_djinn": effect_djinn,
    "effect_harpyie": effect_harpyie,
    "effect_nessie": effect_nessie,
    
    # DRACHEN (9)
    "effect_gust": effect_gust,
    "effect_ember": effect_ember,
    "effect_drachenei": effect_drachenei,
    "effect_scorch": effect_scorch,
    "effect_marina": effect_marina,
    "effect_boulder": effect_boulder,
    "effect_aeris": effect_aeris,
    
    # CAN_EXECUTE FUNKTIONEN
    "can_execute_wassergeist": can_execute_wassergeist,
    "can_execute_medusa": can_execute_medusa,
    "can_execute_schneckenmaid": can_execute_schneckenmaid,
    "can_execute_charybdis": can_execute_charybdis,
    "can_execute_brennender_schaedel": can_execute_brennender_schaedel,
    "can_execute_boulder": can_execute_boulder,
    "can_execute_gust": can_execute_gust,
    "can_execute_ember": can_execute_ember,
    "can_execute_marina": can_execute_marina,
    "can_execute_leviathan": can_execute_leviathan,
    "can_execute_waldgeist": can_execute_waldgeist,
    "can_execute_asmodeus": can_execute_asmodeus,
    "can_execute_mimik": can_execute_mimik,
    "can_execute_junger_waldgeist": can_execute_junger_waldgeist,
    "can_execute_drachenei": can_execute_drachenei,
    "can_execute_aeris": can_execute_aeris,
    "can_execute_erhabener_djinn": can_execute_erhabener_djinn,
}
