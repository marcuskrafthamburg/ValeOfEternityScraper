# Vale of Eternity - Complete Card Database
# Based on game rules and pattern analysis

from enum import Enum
from dataclasses import dataclass
from typing import Callable, Dict, List

class Element(Enum):
    FIRE = "fire"
    WATER = "water" 
    EARTH = "earth"
    AIR = "air"  # Wind
    DRAGON = "dragon"

class EffectTiming(Enum):
    IMMEDIATE = "immediate"
    PERSISTENT = "persistent" 
    ACTIVATION = "activation"

@dataclass
class CardDefinition:
    name: str
    element: Element
    cost: int
    victory_points: int
    effect_timing: EffectTiming
    effect_description: str
    effect_function: Callable = None

# Complete Card Database (70 cards total)
VALE_CARDS = {
    # === FIRE CARDS (15) ===
    # Pattern: Often aggressive, resource generation, damage-oriented
    "fire_01": CardDefinition(
        name="Fire Salamander",
        element=Element.FIRE,
        cost=2,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 2 stones (value 1 each)"
    ),
    
    "fire_02": CardDefinition(
        name="Phoenix",
        element=Element.FIRE,
        cost=6,
        victory_points=3,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 2 cards, then discard 1 card"
    ),
    
    "fire_03": CardDefinition(
        name="Fire Djinn",
        element=Element.FIRE,
        cost=4,
        victory_points=2,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 1 stone (value 3) for each Fire card in your tableau"
    ),
    
    "fire_04": CardDefinition(
        name="Flame Sprite",
        element=Element.FIRE,
        cost=1,
        victory_points=0,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 1 stone (value 1)"
    ),
    
    "fire_05": CardDefinition(
        name="Ifrit",
        element=Element.FIRE,
        cost=8,
        victory_points=4,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="All your Fire cards cost 1 less to summon (minimum 1)"
    ),
    
    "fire_06": CardDefinition(
        name="Fire Elemental",
        element=Element.FIRE,
        cost=3,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Transform one stone (value 1) into stone (value 3)"
    ),
    
    "fire_07": CardDefinition(
        name="Cinder Wolf",
        element=Element.FIRE,
        cost=5,
        victory_points=2,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Draw 1 card if you have 3+ Fire cards"
    ),
    
    "fire_08": CardDefinition(
        name="Fire Dragon Hatchling",
        element=Element.FIRE,
        cost=7,
        victory_points=3,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 2 Victory Points"
    ),
    
    "fire_09": CardDefinition(
        name="Flaming Pegasus",
        element=Element.FIRE,
        cost=4,
        victory_points=2,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Choose: Gain 3 stones (value 1) OR draw 2 cards"
    ),
    
    "fire_10": CardDefinition(
        name="Ember Spirit",
        element=Element.FIRE,
        cost=2,
        victory_points=1,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="When you sell a card, gain 1 extra stone (value 1)"
    ),
    
    "fire_11": CardDefinition(
        name="Molten Golem",
        element=Element.FIRE,
        cost=6,
        victory_points=2,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 1 Victory Point for each different element in your tableau"
    ),
    
    "fire_12": CardDefinition(
        name="Fire Hawk",
        element=Element.FIRE,
        cost=3,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 1 card"
    ),
    
    "fire_13": CardDefinition(
        name="Blazing Centaur",
        element=Element.FIRE,
        cost=5,
        victory_points=3,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="If you have 2+ Fire cards, gain 1 stone (value 6)"
    ),
    
    "fire_14": CardDefinition(
        name="Solar Drake",
        element=Element.FIRE,
        cost=9,
        victory_points=4,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Fire cards in your tableau are worth +1 Victory Point each"
    ),
    
    "fire_15": CardDefinition(
        name="Volcano Titan",
        element=Element.FIRE,
        cost=10,
        victory_points=5,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 1 Victory Point for each Fire card you own (hand + tableau)"
    ),

    # === WATER CARDS (15) ===
    # Pattern: Card draw, hand management, efficiency
    "water_01": CardDefinition(
        name="Water Nymph",
        element=Element.WATER,
        cost=1,
        victory_points=0,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 1 card"
    ),
    
    "water_02": CardDefinition(
        name="Sea Serpent",
        element=Element.WATER,
        cost=7,
        victory_points=4,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Draw 2 cards"
    ),
    
    "water_03": CardDefinition(
        name="Mermaid",
        element=Element.WATER,
        cost=3,
        victory_points=2,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 2 cards, then discard 1 card from hand"
    ),
    
    "water_04": CardDefinition(
        name="Kraken",
        element=Element.WATER,
        cost=12,
        victory_points=6,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Draw 3 cards and gain 1 stone (value 3)"
    ),
    
    "water_05": CardDefinition(
        name="Leviathan",
        element=Element.WATER,
        cost=8,
        victory_points=3,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Maximum hand size +2"
    ),
    
    "water_06": CardDefinition(
        name="Coral Guardian",
        element=Element.WATER,
        cost=4,
        victory_points=2,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="If you have 3+ cards in hand, gain 2 Victory Points"
    ),
    
    "water_07": CardDefinition(
        name="Tide Walker",
        element=Element.WATER,
        cost=2,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 1 card, then you may discard 1 card to gain 1 stone (value 1)"
    ),
    
    "water_08": CardDefinition(
        name="Ocean Spirit",
        element=Element.WATER,
        cost=5,
        victory_points=2,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Whenever you draw a card, gain 1 Victory Point (once per turn)"
    ),
    
    "water_09": CardDefinition(
        name="Water Elemental",
        element=Element.WATER,
        cost=6,
        victory_points=3,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Return 1 card from discard pile to your hand"
    ),
    
    "water_10": CardDefinition(
        name="Dolphin Rider",
        element=Element.WATER,
        cost=3,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 1 card for each Water card in your tableau"
    ),
    
    "water_11": CardDefinition(
        name="Frost Giant",
        element=Element.WATER,
        cost=9,
        victory_points=4,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 1 Victory Point for each card in your hand"
    ),
    
    "water_12": CardDefinition(
        name="Siren",
        element=Element.WATER,
        cost=4,
        victory_points=2,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Look at top 3 cards of deck, put 1 in hand, rest on bottom"
    ),
    
    "water_13": CardDefinition(
        name="Maelstrom",
        element=Element.WATER,
        cost=11,
        victory_points=5,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 4 cards, then discard 2 cards"
    ),
    
    "water_14": CardDefinition(
        name="Pearl Diver",
        element=Element.WATER,
        cost=2,
        victory_points=1,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="If you have 2+ Water cards, draw 1 card"
    ),
    
    "water_15": CardDefinition(
        name="Deep One",
        element=Element.WATER,
        cost=10,
        victory_points=5,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Water cards in your tableau are worth +1 Victory Point each"
    ),

    # === EARTH CARDS (15) ===
    # Pattern: Resource management, stone manipulation, defensive
    "earth_01": CardDefinition(
        name="Stone Golem",
        element=Element.EARTH,
        cost=4,
        victory_points=2,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 1 additional stone slot permanently"
    ),
    
    "earth_02": CardDefinition(
        name="Mountain Giant",
        element=Element.EARTH,
        cost=8,
        victory_points=4,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="All stones (value 1) in your pool become (value 3)"
    ),
    
    "earth_03": CardDefinition(
        name="Crystal Miner",
        element=Element.EARTH,
        cost=2,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Transform 1 stone (value 1) into stone (value 6)"
    ),
    
    "earth_04": CardDefinition(
        name="Earth Elemental",
        element=Element.EARTH,
        cost=5,
        victory_points=2,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain stones equal to number of Earth cards × 1"
    ),
    
    "earth_05": CardDefinition(
        name="Rock Troll",
        element=Element.EARTH,
        cost=6,
        victory_points=3,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Your stones cannot be locked or manipulated by opponents"
    ),
    
    "earth_06": CardDefinition(
        name="Cave Bear",
        element=Element.EARTH,
        cost=3,
        victory_points=2,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 4 stones (value 1 each)"
    ),
    
    "earth_07": CardDefinition(
        name="Granite Sentinel",
        element=Element.EARTH,
        cost=7,
        victory_points=3,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="If you have 15+ total stone value, gain 3 Victory Points"
    ),
    
    "earth_08": CardDefinition(
        name="Ore Prospector",
        element=Element.EARTH,
        cost=1,
        victory_points=0,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 2 stones (value 1 each)"
    ),
    
    "earth_09": CardDefinition(
        name="Diamond Dragon",
        element=Element.EARTH,
        cost=11,
        victory_points=5,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 1 Victory Point for every 3 total stone value you have"
    ),
    
    "earth_10": CardDefinition(
        name="Marble Sphinx",
        element=Element.EARTH,
        cost=9,
        victory_points=4,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 2 additional stone slots permanently"
    ),
    
    "earth_11": CardDefinition(
        name="Quarry Master",
        element=Element.EARTH,
        cost=4,
        victory_points=2,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="When you sell Earth cards, gain +1 extra stone (value 1)"
    ),
    
    "earth_12": CardDefinition(
        name="Bedrock Titan",
        element=Element.EARTH,
        cost=10,
        victory_points=4,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Earth cards cost 2 less to summon (minimum 1)"
    ),
    
    "earth_13": CardDefinition(
        name="Gem Collector",
        element=Element.EARTH,
        cost=3,
        victory_points=1,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Transform all stones (value 1) into stones (value 3)"
    ),
    
    "earth_14": CardDefinition(
        name="Boulder Beast",
        element=Element.EARTH,
        cost=6,
        victory_points=2,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Choose: Gain 6 stones (value 1) OR 2 stones (value 3)"
    ),
    
    "earth_15": CardDefinition(
        name="Stalactite Dragon",
        element=Element.EARTH,
        cost=12,
        victory_points=6,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Earth cards in your tableau are worth +1 Victory Point each"
    ),

    # === AIR CARDS (15) ===  
    # Pattern: Flexibility, combinations, tempo
    "air_01": CardDefinition(
        name="Wind Spirit",
        element=Element.AIR,
        cost=2,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 1 card and gain 1 stone (value 1)"
    ),
    
    "air_02": CardDefinition(
        name="Storm Eagle",
        element=Element.AIR,
        cost=4,
        victory_points=2,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="If you have cards of 3+ different elements, draw 2 cards"
    ),
    
    "air_03": CardDefinition(
        name="Cloud Dragon",
        element=Element.AIR,
        cost=10,
        victory_points=5,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 2 Victory Points for each different element in your tableau"
    ),
    
    "air_04": CardDefinition(
        name="Zephyr",
        element=Element.AIR,
        cost=1,
        victory_points=0,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Look at top card of deck. You may put it in your hand or on bottom"
    ),
    
    "air_05": CardDefinition(
        name="Thunderbird",
        element=Element.AIR,
        cost=8,
        victory_points=4,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Draw 2 cards and gain 1 stone (value 3)"
    ),
    
    "air_06": CardDefinition(
        name="Sylph",
        element=Element.AIR,
        cost=3,
        victory_points=2,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Air cards cost 1 less to summon (minimum 1)"
    ),
    
    "air_07": CardDefinition(
        name="Hurricane",
        element=Element.AIR,
        cost=9,
        victory_points=3,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Return up to 2 cards from discard pile to your hand"
    ),
    
    "air_08": CardDefinition(
        name="Sky Serpent",
        element=Element.AIR,
        cost=6,
        victory_points=3,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 1 stone (value 3) for each Air card in your tableau"
    ),
    
    "air_09": CardDefinition(
        name="Winged Pegasus",
        element=Element.AIR,
        cost=5,
        victory_points=2,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Choose any combination totaling 4: Victory Points, stones (value 1), or cards drawn"
    ),
    
    "air_10": CardDefinition(
        name="Tornado Elemental",
        element=Element.AIR,
        cost=7,
        victory_points=2,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Shuffle your discard pile into deck, then draw 1 card"
    ),
    
    "air_11": CardDefinition(
        name="Griffin Rider",
        element=Element.AIR,
        cost=4,
        victory_points=1,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 1 Victory Point for each different element you already have"
    ),
    
    "air_12": CardDefinition(
        name="Djinn of the Winds",
        element=Element.AIR,
        cost=11,
        victory_points=4,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Once per turn, you may change the element of 1 card in your tableau"
    ),
    
    "air_13": CardDefinition(
        name="Celestial Phoenix",
        element=Element.AIR,
        cost=12,
        victory_points=6,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Return this card to your hand and gain 3 Victory Points"
    ),
    
    "air_14": CardDefinition(
        name="Wind Walker",
        element=Element.AIR,
        cost=3,
        victory_points=1,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="You may summon cards to any position in your tableau"
    ),
    
    "air_15": CardDefinition(
        name="Tempest Lord",
        element=Element.AIR,
        cost=13,
        victory_points=5,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="Air cards in your tableau are worth +1 Victory Point each"
    ),

    # === DRAGON CARDS (10) ===
    # Pattern: Expensive, powerful, game-ending effects
    "dragon_01": CardDefinition(
        name="Young Red Dragon",
        element=Element.DRAGON,
        cost=15,
        victory_points=7,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 3 Victory Points and draw 2 cards"
    ),
    
    "dragon_02": CardDefinition(
        name="Ancient Blue Dragon",
        element=Element.DRAGON,
        cost=18,
        victory_points=8,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 1 Victory Point for each card in your entire tableau"
    ),
    
    "dragon_03": CardDefinition(
        name="Chromatic Dragon",
        element=Element.DRAGON,
        cost=20,
        victory_points=9,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="Gain 3 Victory Points for each different element in your tableau"
    ),
    
    "dragon_04": CardDefinition(
        name="Gold Dragon Hatchling",
        element=Element.DRAGON,
        cost=12,
        victory_points=6,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Choose 2: Draw 3 cards / Gain 2 stones (value 6) / Gain 4 Victory Points"
    ),
    
    "dragon_05": CardDefinition(
        name="Shadow Dragon",
        element=Element.DRAGON,
        cost=16,
        victory_points=7,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="All your cards cost 1 less to summon (minimum 1)"
    ),
    
    "dragon_06": CardDefinition(
        name="Crystal Dragon",
        element=Element.DRAGON,
        cost=14,
        victory_points=6,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Gain 3 additional stone slots permanently and 1 stone (value 6)"
    ),
    
    "dragon_07": CardDefinition(
        name="Prismatic Dragon",
        element=Element.DRAGON,
        cost=22,
        victory_points=10,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="This card counts as all 4 basic elements for scoring purposes"
    ),
    
    "dragon_08": CardDefinition(
        name="Elder Dragon",
        element=Element.DRAGON,
        cost=25,
        victory_points=12,
        effect_timing=EffectTiming.PERSISTENT,
        effect_description="All cards in your tableau are worth +1 Victory Point each"
    ),
    
    "dragon_09": CardDefinition(
        name="Time Dragon",
        element=Element.DRAGON,
        cost=19,
        victory_points=8,
        effect_timing=EffectTiming.IMMEDIATE,
        effect_description="Take 2 additional actions this turn"
    ),
    
    "dragon_10": CardDefinition(
        name="World Dragon",
        element=Element.DRAGON,
        cost=30,
        victory_points=15,
        effect_timing=EffectTiming.ACTIVATION,
        effect_description="If you have 4+ different elements, immediately win the game"
    )
}

def get_cards_by_element(element: Element) -> List[CardDefinition]:
    """Returns all cards of a specific element"""
    return [card for card in VALE_CARDS.values() if card.element == element]

def get_card_by_name(name: str) -> CardDefinition:
    """Returns card by name"""
    for card in VALE_CARDS.values():
        if card.name.lower() == name.lower():
            return card
    return None

# Statistics
def print_deck_stats():
    """Print deck composition statistics"""
    by_element = {}
    by_cost = {}
    by_timing = {}
    
    for card in VALE_CARDS.values():
        # By element
        if card.element not in by_element:
            by_element[card.element] = 0
        by_element[card.element] += 1
        
        # By cost ranges
        cost_range = f"{card.cost//5*5}-{card.cost//5*5+4}"
        if cost_range not in by_cost:
            by_cost[cost_range] = 0
        by_cost[cost_range] += 1
        
        # By timing
        if card.effect_timing not in by_timing:
            by_timing[card.effect_timing] = 0
        by_timing[card.effect_timing] += 1
    
    print("=== VALE OF ETERNITY DECK COMPOSITION ===")
    print(f"Total Cards: {len(VALE_CARDS)}")
    print("\nBy Element:")
    for element, count in by_element.items():
        print(f"  {element.value.title()}: {count}")
    
    print("\nBy Cost Range:")
    for cost_range, count in sorted(by_cost.items()):
        print(f"  {cost_range}: {count}")
        
    print("\nBy Effect Timing:")
    for timing, count in by_timing.items():
        print(f"  {timing.value.title()}: {count}")

if __name__ == "__main__":
    print_deck_stats()
    
    # Example usage
    print("\n=== EXAMPLE CARDS ===")
    print("Fire Cards:")
    for card in get_cards_by_element(Element.FIRE)[:3]:
        print(f"  {card.name} ({card.cost}) - {card.effect_description}")
    
    print("\nDragon Cards:")
    for card in get_cards_by_element(Element.DRAGON)[:3]:
        print(f"  {card.name} ({card.cost}) - {card.effect_description}")