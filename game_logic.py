# Core game logic for Texas A&M Monopoly compatible with pygame_ui_fixed.py

import random
import json

# Board format: [index, name, type, cost, rent, owner]
board = [
    [0,  "Gig ’Em GO",                          "Corner",    None,   None,   None],
    [1,  "Hullabaloo Hall",                     "Property",  60,     15,     None],
    [2,  "Appelt Hall",                         "Property",  60,     18,     None],
    [3,  "Clements Hall",                       "Property",  100,    25,     None],
    [4,  "12th Man Chance",                     "Chance",    None,   None,   None],
    [5,  "Academic Probation / Jail",           "Corner",    None,   None,   None],
    [6,  "Sbisa Dining Hall",                   "Property",  100,    30,     None],
    [7,  "Commons Dining",                      "Property",  120,    35,     None],
    [8,  "Duncan Dining",                       "Property",  140,    40,     None],
    [9,  "Aggie Spirit Rail: Bonfire Route",    "Railroad",  200,    75,     None],
    [10, "Free Parking (Aggie Lot)",            "Corner",    None,   None,   None],
    [11, "Student Rec Center",                  "Property",  160,    50,     None],
    [12, "Academic Building",                   "Property",  180,    60,     None],
    [13, "Century Tree",                        "Property",  200,    70,     None],
    [14, "Traditions Chest",                    "Community Chest", None, None, None],
    [15, "Go To Academic Probation",            "Corner",    None,   None,   None],
    [16, "Kyle Field",                          "Property",  260,    100,    None],
    [17, "Memorial Student Center (MSC)",       "Property",  300,    130,    None],
    [18, "Aggie Park",                          "Property",  350,    160,    None],
    [19, "Yell Practice Chance",                "Chance",    None,   None,   None]
]

players = []  # to be initialized by UI


def save_game(players):
    """Saves the current player data to a file."""
    try:
        with open("save.json", "w") as f:
            json.dump(players, f)
    except:
        pass


def load_game():
    """Loads the saved game data if it exists."""
    try:
        with open("save.json", "r") as f:
            return json.load(f)
    except:
        return None


# Chance & Community Chest

def community_chest(player):
    """This function creates the community chest as a local file and picks a random card then updates the player."""
    community_dict = {
        "Reveille caught you skipping class.": "JAIL_NO_GO",
        "Midnight Yell went harder than expected.": "BACK3",
        "Ring Day went viral.": "PLUS200",
        "Elephant Walk went viral.": "GOTOTREE",
        "Big Red caught you lacking.": "JAIL"
    }
    card_text, effect = random.choice(list(community_dict.items()))
    logs = [f"Community Chest: {card_text}"]

    if effect in ["JAIL", "JAIL_NO_GO"]:
        player['position'] = 5
        logs.append("Go to Jail! (moved to Academic Probation / Jail)")
    elif effect == "BACK3":
        player['position'] = max(0, player['position'] - 3)
        logs.append("Move back 3 spaces.")
    elif effect == "PLUS200":
        player['money'] += 200
        logs.append("+$200.")
    elif effect == "GOTOTREE":
        if player['position'] > 13:
            player['money'] += 200
            logs.append("Passed GO while advancing to Century Tree: +$200.")
        player['position'] = 13
        logs.append("Advance to Century Tree (space 13).")

    return logs


def chance(player):
    """This function creates the chance as a local file and picks a random card then updates the player."""
    chance_dict = {
        "Parents Weekend care package arrives.": 100,
        "Textbook buyback at MSC bookstore.": 50,
        "Parking ticket near Kyle Field.": -75,
        "Pennies on Sully for luck.": -15,
        "Scholarship from former students.": 150,
        "Late-night Sbisa run.": -25
    }
    card_text, value = random.choice(list(chance_dict.items()))
    player['money'] += value
    logs = [f"Chance: {card_text} (Money change: {value})"]
    return logs


def roll_dice():
    """Rolls the dice and returns the number."""
    return random.randint(1, 6)


def handle_move(player, roll):
    """Moves the player based on the dice roll and updates their status."""
    logs = []
    old_pos = player['position']
    new_pos = old_pos + roll

    if new_pos >= len(board):
        new_pos -= len(board)
        player['money'] += 200
        logs.append(f"{player['name']} passed GO and collected $200.")

    player['position'] = new_pos
    logs.append(f"{player['name']} moved to {board[new_pos][1]} (space {new_pos}).")

    space = board[new_pos]
    stype = space[2]

    if stype == "Corner":
        if new_pos == 15:
            player['position'] = 5
            logs.append("Landed on Go To Academic Probation → Sent to Jail (space 5).")
        return logs, None

    if stype == "Chance":
        logs.extend(chance(player))
        return logs, None

    if stype == "Community Chest":
        logs.extend(community_chest(player))
        return logs, None

    if stype in ("Property", "Railroad"):
        owner = space[5]
        if owner is None:
            logs.append(f"{space[1]} is unowned. Price: ${space[3]}.")
            return logs, new_pos
        else:
            if owner is not player:
                rent = space[4] or 0
                player['money'] -= rent
                owner['money'] += rent
                logs.append(f"{player['name']} paid ${rent} rent to {owner['name']}.")
            else:
                logs.append(f"{player['name']} landed on their own property.")
            return logs, None

    return logs, None


def buy_property(player, space_index):
    """This function takes in the players turn and the space they are on and lets them buy a property if they want."""
    space = board[space_index]
    cost = space[3]
    if cost is None:
        return False, "This space cannot be purchased."

    if player['money'] >= cost:
        player['money'] -= cost
        player['properties'].append(space[1])
        board[space_index][5] = player
        return True, f"{player['name']} bought {space[1]} for ${cost}."
    else:
        return False, f"{player['name']} does not have enough money to buy {space[1]}."


def is_bankrupt(player):
    """Checks if a player has no money left."""
    for p in players:
        if p['money'] <= 0:
            return True
    else:
        return False
