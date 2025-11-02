"""
Vale of Eternity - Card Effects
Implementierung aller Karteneffekte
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
    """Rufe Karte aus Auslage zurÃƒÂ¼ck auf Hand"""
    if card in player.tableau:
        player.tableau.remove(card)
        player.hand.append(card)

# ===== CAN_EXECUTE FUNKTIONEN =====

def can_execute_medusa(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Medusa braucht mindestens 1 Karte auf Hand"""
    return len(player.hand) > 0

def can_execute_schneckenmaid(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Schneckenmaid braucht mindestens 1Ãƒâ€”[3] oder 1Ãƒâ€”[6]"""
    has_3 = any(stone and stone.base_type == 3 for stone in player.stones)
    has_6 = any(stone and stone.base_type == 6 for stone in player.stones)
    return has_3 or has_6

def can_execute_charybdis(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Charybdis braucht mindestens 1Ãƒâ€”[3]"""
    return any(stone and stone.base_type == 3 for stone in player.stones)

def can_execute_brennender_schaedel(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Brennender SchÃƒÂ¤del braucht mindestens 1Ãƒâ€”[1]"""
    return any(stone and stone.base_type == 1 for stone in player.stones)

def can_execute_boulder(game: ValeGame, player: Player, timing: EffectTiming) -> bool:
    """Boulder braucht mindestens 1 Person (inkl. selbst) mit [AIR]-Kreatur"""
    for p in game.players:  # ALLE Spieler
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

# ===== FEUER-KARTEN =====

def effect_salamander(game: ValeGame, player: Player):
    """Salamander (Kosten 1, ACTIVATION): Erhalte [1] und [VP]Ãƒâ€”1"""
    player.add_stones([1])
    player.victory_points += 1

def effect_gehoernter_salamander(game: ValeGame, player: Player):
    """GehÃƒÂ¶rnter Salamander (Kosten 2, ACTIVATION): Erhalte 4Ãƒâ€”[1]"""
    player.add_stones([1, 1, 1, 1])

def effect_inkubus(game: ValeGame, player: Player):
    """Inkubus (Kosten 2, IMMEDIATE): Erhalte 2Ãƒâ€”[VP] fÃƒÂ¼r jede Kreatur Ã¢â€°Â¤2 (inkl. selbst)"""
    count = sum(1 for card in player.tableau if card.cost <= 2)
    player.victory_points += count * 2

def effect_hestia(game: ValeGame, player: Player):
    """Hestia (Kosten 0, PERSISTENT): +2 Stein-Slots"""
    player.expand_stone_slots(2)

def effect_wichtel_immediate(game: ValeGame, player: Player):
    """Wichtel (Kosten 0, IMMEDIATE): Erhalte [1], [1]"""
    player.add_stones([1, 1])

def effect_wichtel_activation(game: ValeGame, player: Player):
    """Wichtel (ACTIVATION): ZurÃƒÂ¼ckrufen"""
    # Finde Wichtel in Auslage
    wichtel = next((c for c in player.tableau if c.name == "Wichtel"), None)
    if wichtel:
        recall_card(game, player, wichtel)

def effect_agni(game: ValeGame, player: Player):
    """Agni (Kosten 4, PERSISTENT): [1] haben Wert 2"""
    # Wird durch Modifikatoren-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_sukkubus(game: ValeGame, player: Player):
    """Sukkubus (Kosten 0, IMMEDIATE): Hat du Kreaturen mit Kosten 1,2,3,4 Ã¢â€ â€™ [VP]Ãƒâ€”10"""
    costs_in_tableau = set(card.cost for card in player.tableau)
    if 1 in costs_in_tableau and 2 in costs_in_tableau and 3 in costs_in_tableau and 4 in costs_in_tableau:
        player.victory_points += 10

def effect_lavariese(game: ValeGame, player: Player):
    """Lavariese (Kosten 3, IMMEDIATE): Erhalte [VP]Ãƒâ€”2 fÃƒÂ¼r jede [FIRE]-Kreatur"""
    count = sum(1 for card in player.tableau if card.element == Element.FIRE)
    player.victory_points += count * 2

def effect_phoenix(game: ValeGame, player: Player):
    """PhÃƒÂ¶nix (Kosten 3, PERSISTENT): Immer wenn du beschwÃƒÂ¶rst, erhalte [VP]Ãƒâ€”1 fÃƒÂ¼r jeden gezahlten [1]"""
    # Wird durch Event-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_asmodeus(game: ValeGame, player: Player):
    """Asmodeus (Kosten 4, ACTIVATION): ZurÃƒÂ¼ckrufen: 1 Kreatur mit [IMMEDIATE] und Kosten Ã¢â€°Â¤2"""
    # Finde passende Karten
    eligible = [c for c in player.tableau 
                if c.has_timing(EffectTiming.IMMEDIATE) and c.cost <= 2 and c.name != "Asmodeus"]
    
    if not eligible:
        return
    
    def apply_choice(choices: List[int]):
        """Rufe gewÃƒÂ¤hlte Karte zurÃƒÂ¼ck"""
        card = eligible[choices[0]]
        recall_card(game, player, card)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 Kreatur zum ZurÃƒÂ¼ckrufen (IMMEDIATE, Kosten Ã¢â€°Â¤2)",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_flammenfuchs(game: ValeGame, player: Player):
    """Flammenfuchs (Kosten 1, IMMEDIATE): Erhalte [1] fÃƒÂ¼r jede Kreatur in deiner Hand"""
    count = len(player.hand)
    player.add_stones([1] * count)

def effect_balog(game: ValeGame, player: Player):
    """Balog (Kosten 4, ACTIVATION): ZurÃƒÂ¼ckrufen: 1 [FIRE]-Kreatur mit [IMMEDIATE]"""
    eligible = [c for c in player.tableau 
                if c.element == Element.FIRE and c.has_timing(EffectTiming.IMMEDIATE)]
    if eligible:
        card_to_recall = eligible[0]
        recall_card(game, player, card_to_recall)

def effect_surtur(game: ValeGame, player: Player):
    """Surtur (Kosten 4, IMMEDIATE): Erhalte [VP]Ãƒâ€”2 fÃƒÂ¼r jedes verschiedene Element"""
    elements = set(card.element for card in player.tableau)
    player.victory_points += len(elements) * 2

def effect_brennender_schaedel(game: ValeGame, player: Player):
    """Brennender SchÃƒÂ¤del (Kosten 3, ACTIVATION): Lege 1 [1] ab, dann erhalte [VP]Ãƒâ€”3"""
    # Finde ersten [1] Stein (base_type)
    for i, stone in enumerate(player.stones):
        if stone and stone.base_type == 1:
            player.stones[i] = None
            player.victory_points += 3
            break

def effect_ifrit(game: ValeGame, player: Player):
    """Ifrit (Kosten 2, IMMEDIATE): Erhalte [1] fÃƒÂ¼r jede Kreatur in deiner Auslage"""
    count = len(player.tableau)
    player.add_stones([1] * count)

# ===== WASSER-KARTEN =====

def effect_wassergeist(game: ValeGame, player: Player):
    """Wassergeist (Kosten 1, ACTIVATION): Erhalte [VP]Ãƒâ€”1 fÃƒÂ¼r jeden [3]"""
    count = sum(1 for stone in player.stones if stone and stone.base_type == 3)
    player.victory_points += count

def effect_charybdis(game: ValeGame, player: Player):
    """Charybdis (Kosten 5, ACTIVATION): Lege 1 [3] ab, dann erhalte [VP]Ãƒâ€”5"""
    for i, stone in enumerate(player.stones):
        if stone and stone.base_type == 3:
            player.stones[i] = None
            player.victory_points += 5
            break

def effect_undine_immediate(game: ValeGame, player: Player):
    """Undine (Kosten 1, IMMEDIATE): Erhalte [3]"""
    player.add_stones([3])

def effect_undine_activation(game: ValeGame, player: Player):
    """Undine (ACTIVATION): ZurÃƒÂ¼ckrufen"""
    undine = next((c for c in player.tableau if c.name == "Undine"), None)
    if undine:
        recall_card(game, player, undine)

def effect_erhabene_yuki_onna(game: ValeGame, player: Player):
    """Erhabene Yuki Onna (Kosten 3, IMMEDIATE): Erhalte [VP] = Gesamtwert aller [3]"""
    total = sum(stone.value for stone in player.stones if stone and stone.base_type == 3)
    player.victory_points += total

def effect_hae_tae(game: ValeGame, player: Player):
    """Hae Tae (Kosten 3, PERSISTENT): [3] zÃƒÂ¤hlen als [6], [6] zÃƒÂ¤hlen als [3]"""
    # Wird durch Modifikatoren-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_poseidon(game: ValeGame, player: Player):
    """Poseidon (Kosten 7, IMMEDIATE): Erhalte [VP]Ãƒâ€”3 fÃƒÂ¼r jede [WATER]-Kreatur"""
    count = sum(1 for card in player.tableau if card.element == Element.WATER)
    player.victory_points += count * 3

def effect_yuki_onna(game: ValeGame, player: Player):
    """Yuki Onna (Kosten 0, IMMEDIATE): Lege alle Steine ab und erhalte [VP] = Wert"""
    total = player.get_stone_value()
    player.stones = [None, None, None, None]
    player.victory_points += total

def effect_hydra(game: ValeGame, player: Player):
    """Hydra (Kosten 4, IMMEDIATE): WÃƒÂ¤hle 2: [6] | Ziehe 1 | [3],[3] | [VP]Ãƒâ€”4"""
    
    options = [
        {"name": "Erhalte [6]", "action": "get_6"},
        {"name": "Ziehe 1 Kreatur", "action": "draw"},
        {"name": "Erhalte [3], [3]", "action": "get_3_3"},
        {"name": "Erhalte [VP]Ãƒâ€”4", "action": "get_vp"}
    ]
    
    def apply_choices(choices: List[int]):
        """FÃƒÂ¼hre die gewÃƒÂ¤hlten Optionen aus"""
        for choice in choices:
            if choice == 0:  # Erhalte [6]
                player.add_stones([6])
            elif choice == 1:  # Ziehe 1 Kreatur
                draw_card(game, player, 1)
            elif choice == 2:  # Erhalte [3], [3]
                player.add_stones([3, 3])
            elif choice == 3:  # Erhalte [VP]Ãƒâ€”4
                player.victory_points += 4
    
    # Fordere Entscheidung an
    decision = Decision(
        decision_type="choose_options",
        prompt="WÃƒÂ¤hle 2 Optionen",
        options=options,
        min_choices=2,
        max_choices=2,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choices)

def effect_kappa(game: ValeGame, player: Player):
    """Kappa (Kosten 1, PERSISTENT): Wenn du mit [3] beschwÃƒÂ¶rst, erhalte [VP]Ãƒâ€”2"""
    # Wird durch Event-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_schneckenmaid(game: ValeGame, player: Player):
    """Schneckenmaid (Kosten 3, ACTIVATION): Tausche [3]Ã¢â€ â€[6] oder [6]Ã¢â€ â€[3]Ãƒâ€”3"""
    
    # PrÃƒÂ¼fe welche Optionen verfÃƒÂ¼gbar sind
    has_3 = any(stone and stone.value == 3 for stone in player.stones)
    has_6 = any(stone and stone.value == 6 for stone in player.stones)
    
    options = []
    if has_3:
        options.append({"name": "Tausche 1Ãƒâ€”[3] gegen 1Ãƒâ€”[6]", "action": "3_to_6"})
    if has_6:
        options.append({"name": "Tausche 1Ãƒâ€”[6] gegen 3Ãƒâ€”[3]", "action": "6_to_3"})
    
    if not options:
        return  # Keine Optionen verfÃƒÂ¼gbar
    
    def apply_choice(choices: List[int]):
        """FÃƒÂ¼hre den gewÃƒÂ¤hlten Tausch aus"""
        choice = choices[0]
        option = options[choice]
        
        if option["action"] == "3_to_6":
            # Finde ersten [3] und ersetze mit [6]
            for stone in player.stones:
                if stone and stone.value == 3:
                    stone.value = 6
                    break
        elif option["action"] == "6_to_3":
            # Finde ersten [6], entferne ihn und fÃƒÂ¼ge 3Ãƒâ€”[3] hinzu
            for i, stone in enumerate(player.stones):
                if stone and stone.value == 6:
                    player.stones[i] = None
                    player.add_stones([3, 3, 3])
                    break
    
    decision = Decision(
        decision_type="choose_options",
        prompt="WÃƒÂ¤hle einen Tausch",
        options=options,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_koenigin_der_undinen(game: ValeGame, player: Player):
    """KÃƒÂ¶nigin der Undinen (Kosten 3, ACTIVATION): Erhalte [3]"""
    player.add_stones([3])

def effect_triton(game: ValeGame, player: Player):
    """Triton (Kosten 4, PERSISTENT): Wenn du [WATER] zÃƒÂ¤hmst, erhalte [3],[3]"""
    # Wird durch Event-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_leviathan(game: ValeGame, player: Player):
    """Leviathan (Kosten 4, IMMEDIATE): Erhalte [VP]Ãƒâ€”7. WÃƒÂ¤hle 1 Person, die 1 [DRAGON] ablegt"""
    player.victory_points += 7
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.DRAGON for c in p.tableau)]
    
    if not eligible_players:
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
            prompt=f"{target_player.name} wÃƒÂ¤hlt 1 [DRAGON]-Kreatur zum Ablegen",
            options=dragon_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="WÃƒÂ¤hle 1 Person die 1 [DRAGON]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_wasserriese_immediate(game: ValeGame, player: Player):
    """Wasserriese (Kosten 4, IMMEDIATE): Erhalte [3], [3]"""
    player.add_stones([3, 3])

def effect_wasserriese_persistent(game: ValeGame, player: Player):
    """Wasserriese (PERSISTENT): [3] und [6] haben +1 Wert"""
    # Wird durch Modifikatoren-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_nessie(game: ValeGame, player: Player):
    """Nessie (Kosten 2, ACTIVATION): Hast du keine [DRAGON]-Kreatur, erhalte [VP]Ãƒâ€”2"""
    has_dragon = any(card.element == Element.DRAGON for card in player.tableau)
    if not has_dragon:
        player.victory_points += 2

# ===== ERDE-KARTEN =====

def effect_goblin(game: ValeGame, player: Player):
    """Goblin (Kosten 1, ACTIVATION): WÃƒÂ¤hle 1 Person die [VP]Ãƒâ€”1 verliert. Du erhÃƒÂ¤ltst [VP]Ãƒâ€”1"""
    
    # Finde Spieler mit mindestens 1 VP (inkl. sich selbst)
    eligible_players = [p for p in game.players if p.victory_points > 0]
    
    if not eligible_players:
        return
    
    def apply_choice(choices: List[int]):
        """Ziel verliert 1 VP, Spieler erhÃƒÂ¤lt 1 VP"""
        target = eligible_players[choices[0]]
        target.victory_points -= 1
        player.victory_points += 1
    
    decision = Decision(
        decision_type="choose_player",
        prompt="WÃƒÂ¤hle 1 Person die 1 VP verliert",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_schlammiger_schleim_immediate(game: ValeGame, player: Player):
    """Schlammiger Schleim (Kosten 6, IMMEDIATE): Erhalte [VP]Ãƒâ€”6"""
    player.victory_points += 6

def effect_schlammiger_schleim_activation(game: ValeGame, player: Player):
    """Schlammiger Schleim (ACTIVATION): ZurÃƒÂ¼ckrufen"""
    schleim = next((c for c in player.tableau if "Schleim" in c.name), None)
    if schleim:
        recall_card(game, player, schleim)

def effect_troll(game: ValeGame, player: Player):
    """Troll (Kosten 3, ACTIVATION): Falls du mindestens 1Ãƒâ€”[6] hast, erhalte [VP]Ãƒâ€”3"""
    has_6 = any(stone and stone.value == 6 for stone in player.stones)
    if has_6:
        player.victory_points += 3

def effect_steingolem(game: ValeGame, player: Player):
    """Steingolem (Kosten 6, IMMEDIATE): Tausche jeden Stein gegen [6]"""
    for i, stone in enumerate(player.stones):
        if stone:
            player.stones[i].value = 6

def effect_junger_waldgeist(game: ValeGame, player: Player):
    """Junger Waldgeist (Kosten 0, IMMEDIATE): Lege 1 Kreatur ab und beschwÃƒÂ¶re 1 kostenlos"""
    
    if len(player.hand) < 2:
        return
    
    # Zwei separate Entscheidungen: erst ablegen, dann beschwÃƒÂ¶ren
    cards_to_discard = player.hand.copy()
    
    def after_discard(discard_choices: List[int]):
        """Nach dem Ablegen: WÃƒÂ¤hle Karte zum BeschwÃƒÂ¶ren"""
        # Lege gewÃƒÂ¤hlte Karte ab
        card_to_discard = cards_to_discard[discard_choices[0]]
        player.hand.remove(card_to_discard)
        game.discard.append(card_to_discard)
        
        # Jetzt wÃƒÂ¤hle Karte zum BeschwÃƒÂ¶ren
        remaining_hand = player.hand.copy()
        
        def after_summon(summon_choices: List[int]):
            """BeschwÃƒÂ¶re gewÃƒÂ¤hlte Karte kostenlos"""
            card_to_summon = remaining_hand[summon_choices[0]]
            player.hand.remove(card_to_summon)
            player.tableau.append(card_to_summon)
            
            # IMMEDIATE-Effekt der beschwÃƒÂ¶rten Karte ausfÃƒÂ¼hren
            if card_to_summon.has_timing(EffectTiming.IMMEDIATE):
                if card_to_summon.effect_function:
                    card_to_summon.effect_function(game, player)
        
        # Fordere zweite Entscheidung an
        decision2 = Decision(
            decision_type="choose_card",
            prompt="WÃƒÂ¤hle 1 Karte zum kostenlosen BeschwÃƒÂ¶ren",
            options=remaining_hand,
            min_choices=1,
            max_choices=1,
            player_id=player.id
        )
        game.request_decision(decision2, after_summon)
    
    # Fordere erste Entscheidung an
    decision1 = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 Karte zum Ablegen",
        options=cards_to_discard,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_discard)

def effect_wasserspeier(game: ValeGame, player: Player):
    """Wasserspeier (Kosten 2, PERSISTENT): Wenn du mit [6] beschwÃƒÂ¶rst, erhalte [VP]Ãƒâ€”3"""
    # Wird durch Event-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_goblinsoldat(game: ValeGame, player: Player):
    """Goblinsoldat (Kosten 4, ACTIVATION): Hat 1 andere Person mehr VP als du, erhalte [VP]Ãƒâ€”4. Sonst verliere [VP]Ãƒâ€”4"""
    other_players = [p for p in game.players if p.id != player.id]
    if any(p.victory_points > player.victory_points for p in other_players):
        player.victory_points += 4
    else:
        player.victory_points = max(0, player.victory_points - 4)

def effect_mimik(game: ValeGame, player: Player):
    """Mimik (Kosten 6, ACTIVATION): Nimm 1 [EARTH]-Kreatur vom Ablagestapel auf Hand"""
    earth_cards = [c for c in game.discard if c.element == Element.EARTH]
    
    if not earth_cards:
        return  # Keine EARTH-Karten verfÃƒÂ¼gbar
    
    def apply_choice(choices: List[int]):
        """Nimm die gewÃƒÂ¤hlte Karte"""
        card = earth_cards[choices[0]]
        game.discard.remove(card)
        player.hand.append(card)
    
    # Fordere Entscheidung an
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 EARTH-Kreatur vom Ablagestapel",
        options=earth_cards,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_zerberus(game: ValeGame, player: Player):
    """Zerberus (Kosten 5, IMMEDIATE): Lege bis zu 3 Kreaturen aus deiner Auslage ab"""
    
    if len(player.tableau) <= 1:  # Nur Zerberus selbst
        return
    
    # Alle Kreaturen auÃƒÅ¸er Zerberus selbst
    other_creatures = [c for c in player.tableau if c.name != "Zerberus"]
    
    def apply_choices(choices: List[int]):
        """Lege gewÃƒÂ¤hlte Kreaturen ab"""
        for idx in sorted(choices, reverse=True):  # RÃƒÂ¼ckwÃƒÂ¤rts damit Indizes stimmen
            card = other_creatures[idx]
            player.tableau.remove(card)
            game.discard.append(card)
    
    # Fordere Entscheidung an
    decision = Decision(
        decision_type="choose_cards",
        prompt="WÃƒÂ¤hle bis zu 3 Kreaturen zum Ablegen",
        options=other_creatures,
        min_choices=0,
        max_choices=min(3, len(other_creatures)),
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choices)

def effect_behemoth(game: ValeGame, player: Player):
    """Behemoth (Kosten 9, IMMEDIATE): Erhalte [VP]Ãƒâ€”3 fÃƒÂ¼r jedes verschiedene Element"""
    elements = set(card.element for card in player.tableau)
    player.victory_points += len(elements) * 3

def effect_basilisk(game: ValeGame, player: Player):
    """Basilisk (Kosten 3, ACTIVATION): Verliere 0/1/2 VP, erhalte [1]/[3]/[6]"""
    
    options = [
        {"name": "Verliere 0 VP, erhalte [1]", "vp_cost": 0, "stone": 1},
        {"name": "Verliere 1 VP, erhalte [3]", "vp_cost": 1, "stone": 3},
        {"name": "Verliere 2 VP, erhalte [6]", "vp_cost": 2, "stone": 6}
    ]
    
    # Nur verfÃƒÂ¼gbare Optionen zeigen (genug VP)
    available_options = [opt for opt in options if player.victory_points >= opt["vp_cost"]]
    
    if not available_options:
        return
    
    def apply_choice(choices: List[int]):
        """FÃƒÂ¼hre gewÃƒÂ¤hlten Trade aus"""
        option = available_options[choices[0]]
        player.victory_points -= option["vp_cost"]
        player.add_stones([option["stone"]])
    
    decision = Decision(
        decision_type="choose_options",
        prompt="WÃƒÂ¤hle VPÃ¢â€ â€™Stein Tausch",
        options=available_options,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_sandriese(game: ValeGame, player: Player):
    """Sandriese (Kosten 10, IMMEDIATE): Erhalte [VP]Ãƒâ€”4 fÃƒÂ¼r jede [EARTH]-Kreatur"""
    count = sum(1 for card in player.tableau if card.element == Element.EARTH)
    player.victory_points += count * 4

def effect_medusa(game: ValeGame, player: Player):
    """Medusa (Kosten 4, ACTIVATION): Lege 1 Kreatur von Hand ab, erhalte [6]"""
    if not player.hand:
        return
    
    def apply_choice(choices: List[int]):
        """Lege gewÃƒÂ¤hlte Karte ab"""
        card = player.hand[choices[0]]
        player.hand.remove(card)
        game.discard.append(card)
        player.add_stones([6])
    
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 Karte von deiner Hand zum Ablegen",
        options=player.hand,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_felsengolem(game: ValeGame, player: Player):
    """Felsengolem (Kosten 6, IMMEDIATE): Erhalte [VP] = Gesamtwert aller [6]"""
    total = sum(stone.value for stone in player.stones if stone and stone.value == 6)
    player.victory_points += total

def effect_waldgeist(game: ValeGame, player: Player):
    """Waldgeist (Kosten 2, IMMEDIATE): Lege 1 Kreatur ab, erhalte [VP] = Kosten"""
    if not player.hand:
        return
    
    def apply_choice(choices: List[int]):
        """Lege gewÃƒÂ¤hlte Karte ab und erhalte VP"""
        card = player.hand[choices[0]]
        vp_gain = card.cost
        player.hand.remove(card)
        game.discard.append(card)
        player.victory_points += vp_gain
    
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 Karte von deiner Hand zum Ablegen",
        options=player.hand,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

# ===== LUFT-KARTEN =====

def effect_erhabener_djinn(game: ValeGame, player: Player):
    """Erhabener Djinn (Kosten 5, ACTIVATION): Kopiere [ACTIVATION] von 1 anderen Kreatur"""
    
    # Finde alle Kreaturen mit ACTIVATION (auÃƒÅ¸er Djinn selbst)
    eligible = [c for c in player.tableau 
                if c.has_timing(EffectTiming.ACTIVATION) and c.name != "Erhabener Djinn"]
    
    if not eligible:
        return
    
    def apply_choice(choices: List[int]):
        """Kopiere und aktiviere gewÃƒÂ¤hlten Effekt"""
        card = eligible[choices[0]]
        if card.effect_function:
            card.effect_function(game, player)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 Kreatur deren ACTIVATION-Effekt du kopieren mÃƒÂ¶chtest",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_odin(game: ValeGame, player: Player):
    """Odin (Kosten 6, ACTIVATION): <6 Karten: [VP]Ãƒâ€”2, sonst [6]"""
    if len(player.hand) < 6:
        player.victory_points += 2
    else:
        player.add_stones([6])

def effect_djinn(game: ValeGame, player: Player):
    """Djinn (Kosten 4, IMMEDIATE): Aktiviere alle [ACTIVATION]-Effekte"""
    for card in player.tableau:
        if card.has_timing(EffectTiming.ACTIVATION) and card.effect_function:
            card.effect_function(game, player)

def effect_freyja(game: ValeGame, player: Player):
    """Freyja (Kosten 7, ACTIVATION): Erhalte [VP]Ãƒâ€”1 fÃƒÂ¼r jede Kreatur mit [ACTIVATION]"""
    count = sum(1 for card in player.tableau if card.has_timing(EffectTiming.ACTIVATION))
    player.victory_points += count

def effect_qilin(game: ValeGame, player: Player):
    """Qilin (Kosten 10, IMMEDIATE): Erhalte [VP]Ãƒâ€”2 fÃƒÂ¼r jede Kreatur in Auslage"""
    count = len(player.tableau)
    player.victory_points += count * 2

def effect_rudra(game: ValeGame, player: Player):
    """Rudra (Kosten 8, IMMEDIATE): Erhalte [VP]Ãƒâ€”2 fÃƒÂ¼r jede Kreatur in Hand"""
    count = len(player.hand)
    player.victory_points += count * 2

def effect_luftgeist_immediate(game: ValeGame, player: Player):
    """Luftgeist (Kosten 3, IMMEDIATE): Ziehe 1 Kreatur"""
    draw_card(game, player, 1)

def effect_luftgeist_activation(game: ValeGame, player: Player):
    """Luftgeist (ACTIVATION): ZurÃƒÂ¼ckrufen"""
    luftgeist = next((c for c in player.tableau if c.name == "Luftgeist"), None)
    if luftgeist:
        recall_card(game, player, luftgeist)

def effect_sylphe_immediate(game: ValeGame, player: Player):
    """Sylphe (Kosten 4, IMMEDIATE): Ziehe 1 Kreatur"""
    draw_card(game, player, 1)

def effect_sylphe_persistent(game: ValeGame, player: Player):
    """Sylphe (PERSISTENT): Immer wenn du beschwÃƒÂ¶rst, erhalte [VP]Ãƒâ€”1"""
    # Wird durch Event-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_harpyie(game: ValeGame, player: Player):
    """Harpyie (Kosten 3, ACTIVATION): Gleich viele Karten Hand=Auslage Ã¢â€ â€™ [VP]Ãƒâ€”3"""
    if len(player.hand) == len(player.tableau):
        player.victory_points += 3

def effect_greif(game: ValeGame, player: Player):
    """Greif (Kosten 7, ACTIVATION): Ziehe 1 Kreatur"""
    draw_card(game, player, 1)

def effect_pegasus_immediate(game: ValeGame, player: Player):
    """Pegasus (Kosten 3, IMMEDIATE): Ziehe 1 Kreatur"""
    draw_card(game, player, 1)

def effect_pegasus_persistent(game: ValeGame, player: Player):
    """Pegasus (PERSISTENT): BeschwÃƒÂ¶rungskosten -1"""
    # Wird durch Modifikatoren-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_boreas(game: ValeGame, player: Player):
    """Boreas (Kosten 4, IMMEDIATE): Erhalte [1] fÃƒÂ¼r jede [AIR]-Kreatur. Dann ZurÃƒÂ¼ckrufen"""
    count = sum(1 for card in player.tableau if card.element == Element.AIR)
    player.add_stones([1] * count)
    boreas = next((c for c in player.tableau if c.name == "Boreas"), None)
    if boreas:
        recall_card(game, player, boreas)

def effect_hippogreif_immediate(game: ValeGame, player: Player):
    """Hippogreif (Kosten 4, IMMEDIATE): Ziehe 1 Kreatur"""
    draw_card(game, player, 1)

def effect_hippogreif_persistent(game: ValeGame, player: Player):
    """Hippogreif (PERSISTENT): [AIR] BeschwÃƒÂ¶rungskosten -2"""
    # Wird durch Modifikatoren-System behandelt (TODO spÃƒÂ¤ter)
    pass

def effect_walkuere(game: ValeGame, player: Player):
    """WalkÃƒÂ¼re (Kosten 5, ACTIVATION): Erhalte [1] fÃƒÂ¼r jedes verschiedene Element"""
    elements = set(card.element for card in player.tableau)
    player.add_stones([1] * len(elements))

def effect_tengu(game: ValeGame, player: Player):
    """Tengu (Kosten 3, IMMEDIATE): Erhalte [VP]Ãƒâ€”6. Lege auf Deck"""
    player.victory_points += 6
    tengu = next((c for c in player.tableau if c.name == "Tengu"), None)
    if tengu:
        player.tableau.remove(tengu)
        game.deck.append(tengu)

# ===== DRACHEN-KARTEN =====

def effect_eternity(game: ValeGame, player: Player):
    """Eternity (Kosten 12, IMMEDIATE): Erhalte [VP]Ãƒâ€”4 fÃƒÂ¼r jedes verschiedene Element"""
    elements = set(card.element for card in player.tableau)
    player.victory_points += len(elements) * 4

def effect_gust(game: ValeGame, player: Player):
    """Gust (Kosten 8, IMMEDIATE): Erhalte [VP]Ãƒâ€”8. WÃƒÂ¤hle 1 Person, die 1 [EARTH] ablegt"""
    player.victory_points += 8
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.EARTH for c in p.tableau)]
    
    if not eligible_players:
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
            prompt=f"{target_player.name} wÃƒÂ¤hlt 1 [EARTH]-Kreatur zum Ablegen",
            options=earth_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="WÃƒÂ¤hle 1 Person die 1 [EARTH]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_ember(game: ValeGame, player: Player):
    """Ember (Kosten 7, IMMEDIATE): Erhalte [VP]Ãƒâ€”7. WÃƒÂ¤hle 1 Person, die 1 [WATER] ablegt"""
    player.victory_points += 7
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.WATER for c in p.tableau)]
    
    if not eligible_players:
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
            prompt=f"{target_player.name} wÃƒÂ¤hlt 1 [WATER]-Kreatur zum Ablegen",
            options=water_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="WÃƒÂ¤hle 1 Person die 1 [WATER]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_drachenei(game: ValeGame, player: Player):
    """Drachenei (Kosten 3, IMMEDIATE): Wirf ab und beschwÃƒÂ¶re 1 [DRAGON] kostenlos"""
    
    # Finde Dragons auf Hand
    dragons = [c for c in player.hand if c.element == Element.DRAGON]
    
    if not dragons:
        return
    
    # PrÃƒÂ¼fe ob Platz im Tableau
    if len(player.tableau) >= player.max_tableau_size:
        return
    
    def apply_choice(choices: List[int]):
        """BeschwÃƒÂ¶re gewÃƒÂ¤hlten Dragon"""
        dragon = dragons[choices[0]]
        
        # Entferne Drachenei aus Auslage
        drachenei = next((c for c in player.tableau if c.name == "Drachenei"), None)
        if drachenei:
            player.tableau.remove(drachenei)
            game.discard.append(drachenei)
        
        # BeschwÃƒÂ¶re Dragon kostenlos
        player.hand.remove(dragon)
        player.tableau.append(dragon)
        
        # IMMEDIATE-Effekt des Dragons ausfÃƒÂ¼hren
        if dragon.has_timing(EffectTiming.IMMEDIATE):
            if dragon.effect_function:
                dragon.effect_function(game, player)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 DRAGON zum kostenlosen BeschwÃƒÂ¶ren",
        options=dragons,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_willow(game: ValeGame, player: Player):
    """Willow (Kosten 10, IMMEDIATE): Erhalte [1],[3],[6] und [VP]Ãƒâ€”3. Ziehe 1"""
    player.add_stones([1, 3, 6])
    player.victory_points += 3
    draw_card(game, player, 1)

def effect_scorch(game: ValeGame, player: Player):
    """Scorch (Kosten 9, IMMEDIATE): Kopiere [IMMEDIATE] von 1 anderen Kreatur"""
    
    # Finde alle Kreaturen mit IMMEDIATE (auÃƒÅ¸er Scorch selbst)
    eligible = [c for c in player.tableau 
                if c.has_timing(EffectTiming.IMMEDIATE) and c.name != "Scorch"]
    
    if not eligible:
        return
    
    def apply_choice(choices: List[int]):
        """Kopiere und fÃƒÂ¼hre gewÃƒÂ¤hlten Effekt aus"""
        card = eligible[choices[0]]
        if card.effect_function:
            card.effect_function(game, player)
    
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 Kreatur deren IMMEDIATE-Effekt du kopieren mÃƒÂ¶chtest",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

def effect_marina(game: ValeGame, player: Player):
    """Marina (Kosten 7, IMMEDIATE): Erhalte [VP]Ãƒâ€”7. WÃƒÂ¤hle 1 Person, die 1 [FIRE] ablegt"""
    player.victory_points += 7
    
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.FIRE for c in p.tableau)]
    
    if not eligible_players:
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
            prompt=f"{target_player.name} wÃƒÂ¤hlt 1 [FIRE]-Kreatur zum Ablegen",
            options=fire_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id
        )
        game.request_decision(decision2, after_card_choice)
    
    decision1 = Decision(
        decision_type="choose_player",
        prompt="WÃƒÂ¤hle 1 Person die 1 [FIRE]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_tidal(game: ValeGame, player: Player):
    """Tidal (Kosten 5, IMMEDIATE): Erhalte [VP]Ãƒâ€”5 fÃƒÂ¼r jede [DRAGON]-Kreatur"""
    count = sum(1 for card in player.tableau if card.element == Element.DRAGON)
    player.victory_points += count * 5

def effect_boulder(game: ValeGame, player: Player):
    """Boulder (Kosten 8, IMMEDIATE): Erhalte [VP]Ãƒâ€”8. WÃƒÂ¤hle 1 Person, die 1 [AIR] ablegt"""
    player.victory_points += 8
    
    # Finde Spieler mit [AIR]-Kreaturen
    eligible_players = [p for p in game.players 
                       if any(c.element == Element.AIR for c in p.tableau)]
    
    if not eligible_players:
        return
    
    def after_player_choice(player_choices: List[int]):
        """Nachdem Spieler gewÃƒÂ¤hlt wurde, wÃƒÂ¤hle Karte"""
        target_player = eligible_players[player_choices[0]]
        air_cards = [c for c in target_player.tableau if c.element == Element.AIR]
        
        def after_card_choice(card_choices: List[int]):
            """Lege gewÃƒÂ¤hlte Karte ab"""
            card = air_cards[card_choices[0]]
            target_player.tableau.remove(card)
            game.discard.append(card)
        
        # WÃƒÂ¤hle Karte
        decision2 = Decision(
            decision_type="choose_card",
            prompt=f"{target_player.name} wÃƒÂ¤hlt 1 [AIR]-Kreatur zum Ablegen",
            options=air_cards,
            min_choices=1,
            max_choices=1,
            player_id=target_player.id  # WICHTIG: Target wÃƒÂ¤hlt seine Karte!
        )
        game.request_decision(decision2, after_card_choice)
    
    # WÃƒÂ¤hle Spieler
    decision1 = Decision(
        decision_type="choose_player",
        prompt="WÃƒÂ¤hle 1 Person die 1 [AIR]-Kreatur ablegen muss",
        options=eligible_players,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    game.request_decision(decision1, after_player_choice)

def effect_aeris(game: ValeGame, player: Player):
    """Aeris (Kosten 9, IMMEDIATE): ZurÃƒÂ¼ckrufen: 1 andere Kreatur. Erhalte [VP] = Kosten"""
    
    # Finde alle Kreaturen auÃƒÅ¸er Aeris selbst
    eligible = [c for c in player.tableau if c.name != "Aeris"]
    
    if not eligible:
        return
    
    def apply_choice(choices: List[int]):
        """Rufe gewÃƒÂ¤hlte Kreatur zurÃƒÂ¼ck"""
        card = eligible[choices[0]]
        vp_gain = card.cost
        
        # ZurÃƒÂ¼ckrufen
        recall_card(game, player, card)
        
        # VP erhalten
        player.victory_points += vp_gain
        
        # Aeris bleibt in Auslage!
    
    decision = Decision(
        decision_type="choose_card",
        prompt="WÃƒÂ¤hle 1 Kreatur zum ZurÃƒÂ¼ckrufen (erhÃƒÂ¤ltst VP = Kosten)",
        options=eligible,
        min_choices=1,
        max_choices=1,
        player_id=player.id
    )
    
    game.request_decision(decision, apply_choice)

# Mapping: Card ID Ã¢â€ â€™ Effect Function
# Mapping: Function Name String â†’ Actual Function
CARD_EFFECTS = {
    # FEUER
    "effect_salamander": effect_salamander,
    "effect_gehoernter_salamander": effect_gehoernter_salamander,
    "effect_inkubus": effect_inkubus,
    "effect_hestia": effect_hestia,
    "effect_wichtel_immediate": effect_wichtel_immediate,
    "effect_wichtel_activation": effect_wichtel_activation,
    "effect_agni": effect_agni,
    "effect_sukkubus": effect_sukkubus,
    "effect_lavariese": effect_lavariese,
    "effect_phoenix": effect_phoenix,
    "effect_asmodeus": effect_asmodeus,
    "effect_flammenfuchs": effect_flammenfuchs,
    "effect_balog": effect_balog,
    "effect_surtur": effect_surtur,
    "effect_brennender_schaedel": effect_brennender_schaedel,
    "effect_ifrit": effect_ifrit,
    
    # WASSER
    "effect_wassergeist": effect_wassergeist,
    "effect_charybdis": effect_charybdis,
    "effect_undine_immediate": effect_undine_immediate,
    "effect_undine_activation": effect_undine_activation,
    "effect_erhabene_yuki_onna": effect_erhabene_yuki_onna,
    "effect_hae_tae": effect_hae_tae,
    "effect_poseidon": effect_poseidon,
    "effect_yuki_onna": effect_yuki_onna,
    "effect_hydra": effect_hydra,
    "effect_kappa": effect_kappa,
    "effect_schneckenmaid": effect_schneckenmaid,
    "effect_koenigin_der_undinen": effect_koenigin_der_undinen,
    "effect_triton": effect_triton,
    "effect_leviathan": effect_leviathan,
    "effect_wasserriese_immediate": effect_wasserriese_immediate,
    "effect_wasserriese_persistent": effect_wasserriese_persistent,
    "effect_nessie": effect_nessie,
    
    # ERDE
    "effect_goblin": effect_goblin,
    "effect_schlammiger_schleim_immediate": effect_schlammiger_schleim_immediate,
    "effect_schlammiger_schleim_activation": effect_schlammiger_schleim_activation,
    "effect_troll": effect_troll,
    "effect_steingolem": effect_steingolem,
    "effect_junger_waldgeist": effect_junger_waldgeist,
    "effect_wasserspeier": effect_wasserspeier,
    "effect_goblinsoldat": effect_goblinsoldat,
    "effect_mimik": effect_mimik,
    "effect_zerberus": effect_zerberus,
    "effect_behemoth": effect_behemoth,
    "effect_basilisk": effect_basilisk,
    "effect_sandriese": effect_sandriese,
    "effect_medusa": effect_medusa,
    "effect_felsengolem": effect_felsengolem,
    "effect_waldgeist": effect_waldgeist,
    
    # LUFT
    "effect_erhabener_djinn": effect_erhabener_djinn,
    "effect_odin": effect_odin,
    "effect_djinn": effect_djinn,
    "effect_freyja": effect_freyja,
    "effect_qilin": effect_qilin,
    "effect_rudra": effect_rudra,
    "effect_luftgeist_immediate": effect_luftgeist_immediate,
    "effect_luftgeist_activation": effect_luftgeist_activation,
    "effect_sylphe_immediate": effect_sylphe_immediate,
    "effect_sylphe_persistent": effect_sylphe_persistent,
    "effect_harpyie": effect_harpyie,
    "effect_greif": effect_greif,
    "effect_pegasus_immediate": effect_pegasus_immediate,
    "effect_pegasus_persistent": effect_pegasus_persistent,
    "effect_boreas": effect_boreas,
    "effect_hippogreif_immediate": effect_hippogreif_immediate,
    "effect_hippogreif_persistent": effect_hippogreif_persistent,
    "effect_walkuere": effect_walkuere,
    "effect_tengu": effect_tengu,
    
    # DRACHEN
    "effect_eternity": effect_eternity,
    "effect_gust": effect_gust,
    "effect_ember": effect_ember,
    "effect_drachenei": effect_drachenei,
    "effect_willow": effect_willow,
    "effect_scorch": effect_scorch,
    "effect_marina": effect_marina,
    "effect_tidal": effect_tidal,
    "effect_boulder": effect_boulder,
    "effect_aeris": effect_aeris,
}
