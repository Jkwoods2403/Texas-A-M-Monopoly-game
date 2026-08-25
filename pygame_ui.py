# pygame_ui.py

import pygame
import sys
from game_logic import (
    board, roll_dice, handle_move, buy_property, is_bankrupt, players, save_game, load_game
)

pygame.init()
pygame.font.init()

# Window size
WIDTH, HEIGHT = 1400, 900
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Texas A&M Monopoly")

# Fonts
SM = pygame.font.SysFont("Arial", 12)
MD = pygame.font.SysFont("Arial", 16)

# Colors
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
GREY = (220, 220, 220)
DARK_GREY = (180, 180, 180)
BLUE = (60, 80, 220)
TOKEN_COLORS = [(220, 30, 30), (30, 80, 220), (30, 180, 60), (255, 140, 0)]

# Board layout
BOARD_LEFT = 50
BOARD_TOP = 50
TILE_SIZE = 110  
BOARD_SIZE = TILE_SIZE * 6  

# UI panel 
UI_LEFT = BOARD_LEFT + BOARD_SIZE + 80  
UI_WIDTH = WIDTH - UI_LEFT - 40

instructions_mode = False

# Buttons
class Button:
    """Creates a button and checks for clicks."""
    def __init__(self, x, y, w, h, text, font=MD):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font

    def draw(self, surf, bg=GREY):
        pygame.draw.rect(surf, bg, self.rect)
        pygame.draw.rect(surf, BLACK, self.rect, 2)
        label = self.font.render(self.text, True, BLACK)
        surf.blit(label, (self.rect.x + 8, self.rect.y + (self.rect.h - label.get_height()) // 2))

    def clicked(self, pos):
        return self.rect.collidepoint(pos)


roll_btn = Button(UI_LEFT + 10, 120, 180, 40, "Roll Dice")
buy_yes_btn = Button(UI_LEFT + 10, 180, 80, 30, "Buy: YES", font=SM)
buy_no_btn = Button(UI_LEFT + 110, 180, 80, 30, "Buy: NO", font=SM)
endturn_btn = Button(UI_LEFT + 10, 230, 180, 30, "End Turn", font=SM)
inst_btn = Button(UI_LEFT + 10, 270, 180, 30, "Instructions", font=SM)
save_btn = Button(UI_LEFT + 10, 310, 180, 30, "Save Game", font=SM)
load_btn = Button(UI_LEFT + 10, 350, 180, 30, "Load Game", font=SM)

# Game state
current_idx = 0
logs = []
pending_buy = None
last_roll = 0
turn_has_rolled = False

# Logging
def add_log(msg):
    """Adds new text to the game log."""
    logs.append(msg)
    if len(logs) > 20:
        logs.pop(0)

# grid/map
def tile_rect(idx):
    """Gets the correct position of a tile based on its index."""
    left = BOARD_LEFT
    top = BOARD_TOP
    size = TILE_SIZE
    
    # Bottom row:
    # 0=Gig Em GO
    if 0 <= idx <= 4:
        return pygame.Rect(left + idx * size, top + 5 * size, size, size)
    
    # Right column
    # 5=Academic Probation (corner)
    elif idx == 5:
        return pygame.Rect(left + 5 * size, top + 5 * size, size, size)
    elif 6 <= idx <= 9:
        return pygame.Rect(left + 5 * size, top + (5 - (idx - 5)) * size, size, size)
    
    # Top row
    # 10=Free Parking ]
    elif idx == 10:
        return pygame.Rect(left + 5 * size, top, size, size)
    elif 11 <= idx <= 14:
        return pygame.Rect(left + (5 - (idx - 10)) * size, top, size, size)
    
    # Left column\
    # 15=Go To Academic Probation 
    elif idx == 15:
        return pygame.Rect(left, top, size, size)
    elif 16 <= idx <= 19:
        return pygame.Rect(left, top + (idx - 15) * size, size, size)
    
    else:
        return pygame.Rect(left, top, size, size)

# Draw board
def draw_board():
    """Draws the game board tiles on the screen."""
    pygame.draw.rect(WIN, BLACK, (BOARD_LEFT-3, BOARD_TOP-3, 6*TILE_SIZE+6, 6*TILE_SIZE+6), 4)
    
    for i in range(20):
        r = tile_rect(i)
        pygame.draw.rect(WIN, GREY, r)
        pygame.draw.rect(WIN, BLACK, r, 2)
        
        name = board[i][1]
        # Wrap text for long names
        if len(name) > 16:
            words = name.split()
            line1 = words[0] if len(words[0]) <= 16 else words[0][:16]
            line2 = " ".join(words[1:]) if len(words) > 1 else ""
            if len(line2) > 16:
                line2 = line2[:16] + "..."
            label1 = SM.render(line1, True, BLACK)
            label2 = SM.render(line2, True, BLACK)
            WIN.blit(label1, (r.x + 4, r.y + 4))
            WIN.blit(label2, (r.x + 4, r.y + 18))
        else:
            label = SM.render(name, True, BLACK)
            WIN.blit(label, (r.x + 4, r.y + 4))
        
        stype = board[i][2]
        if stype in ["Property", "Railroad"] and board[i][3]:
            price_label = SM.render(f"${board[i][3]}", True, DARK_GREY)
            WIN.blit(price_label, (r.x + 4, r.y + r.h - 18))
        else:
            type_label = SM.render(stype, True, DARK_GREY)
            WIN.blit(type_label, (r.x + 4, r.y + r.h - 18))
        
        owner = board[i][5]
        if owner is not None:
            owner_index = players.index(owner)
            color = TOKEN_COLORS[owner_index % len(TOKEN_COLORS)]
            pygame.draw.rect(WIN, color, (r.right-16, r.y+4, 12, 12))

# Draw player tokens
def draw_players():
    """Draws the player tokens based on their position."""
    positions_count = {}
    for p in players:
        positions_count.setdefault(p['position'], 0)
        positions_count[p['position']] += 1

    offsets_map = {
        1: [(0,0)], 
        2: [(-15,0),(15,0)], 
        3: [(-15,-15),(15,-15),(0,15)], 
        4: [(-15,-15),(15,-15),(-15,15),(15,15)]
    }
    drawn_count = {}
    
    for idx, p in enumerate(players):
        pos = p['position']
        r = tile_rect(pos)
        count = positions_count.get(pos, 1)
        drawn_count.setdefault(pos, 0)
        ox, oy = offsets_map.get(count, offsets_map[1])[drawn_count[pos] % count]
        drawn_count[pos] += 1
        cx = r.centerx + ox
        cy = r.centery + oy
        pygame.draw.circle(WIN, TOKEN_COLORS[idx % len(TOKEN_COLORS)], (cx, cy), 12)
        letter = SM.render(p['name'][0].upper(), True, WHITE)
        WIN.blit(letter, (cx - letter.get_width()//2, cy - letter.get_height()//2))

# Draw UI panel
def draw_ui():
    """Draws the user interface and updates things on the panel."""
    pygame.draw.rect(WIN, (245, 245, 245), (UI_LEFT, 20, UI_WIDTH, HEIGHT-40))
    pygame.draw.rect(WIN, BLACK, (UI_LEFT, 20, UI_WIDTH, HEIGHT-40), 2)
    
    roll_btn.draw(WIN, bg=GREY if turn_has_rolled else WHITE)
    buy_yes_btn.draw(WIN)
    buy_no_btn.draw(WIN)
    endturn_btn.draw(WIN)
    inst_btn.draw(WIN)
    save_btn.draw(WIN)
    load_btn.draw(WIN)

    if not players:
        return

    p = players[current_idx]

    # Player info in UI panel
    title = MD.render(f"{p['name']}'s Turn", True, BLUE)
    WIN.blit(title, (UI_LEFT + 15, 30))

    money = SM.render(f"Money: ${p['money']}", True, BLACK)
    WIN.blit(money, (UI_LEFT + 15, 65))
    
    props_text = "Properties: " + (", ".join(p['properties']) if p['properties'] else "None")
    # Wrap properties if too long
    if len(props_text) > 35:
        props_text = props_text[:35] + "..."
    props_label = SM.render(props_text, True, BLACK)
    WIN.blit(props_label, (UI_LEFT + 15, 90))

    # Instructions toggle view
    if instructions_mode:
        inst = [
            "Roll Dice to move",
            "Buy property if unowned",
            "Pay rent if owned",
            "End turn when done",
            "Last one with money wins"
        ]
        y = 500
        for line in inst:
            WIN.blit(SM.render(line, True, BLACK), (UI_LEFT + 15, y))
            y += 22
        return


    # Game log moved to RIGHT PANEL
    log_title = MD.render("Game Log", True, BLACK)
    WIN.blit(log_title, (UI_LEFT + UI_WIDTH - 210, 30))

    y = 60
    for msg in logs:
        if len(msg) > 48:
            msg = msg[:48] + "..."
        txt = SM.render(msg, True, BLACK)
        if y + txt.get_height() < HEIGHT - 30:
            WIN.blit(txt, (UI_LEFT + UI_WIDTH - 210, y))
            y += 18

# Player setup
def setup_players_screen():
    """Sets up the players when the game loads or starts."""
    global players
    if not players:
        for i in range(2):  # default 2 players
            players.append({"name": f"Player{i+1}", "money": 1500, "position": 0, "properties": []})

# Main loop
def main():
    """Runs the main game loop and controls gameplay."""
    
    global current_idx, pending_buy, last_roll, turn_has_rolled, instructions_mode
    setup_players_screen()
    clock = pygame.time.Clock()
    running = True

    while running:
        WIN.fill(WHITE)
        draw_board()
        draw_players()
        draw_ui()
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_game(players)
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                current_player = players[current_idx]

                # Instructions toggle
                if inst_btn.clicked(pos):
                    instructions_mode = not instructions_mode

                # Save game
                if save_btn.clicked(pos):
                    save_game(players)
                    add_log("Game Saved")

                # Load game
                if load_btn.clicked(pos):
                    loaded = load_game()
                    if loaded:
                        players.clear()
                        players.extend(loaded)
                        add_log("Game Loaded")

                # Roll dice
                if roll_btn.clicked(pos) and not turn_has_rolled and pending_buy is None:
                    last_roll = roll_dice()
                    add_log(f"{current_player['name']} rolled a {last_roll}")
                    events, buy_space = handle_move(current_player, last_roll)
                    for e in events:
                        add_log(e)
                    pending_buy = buy_space
                    turn_has_rolled = True

                # Buy property
                elif buy_yes_btn.clicked(pos) and pending_buy is not None:
                    success, msg = buy_property(current_player, pending_buy)
                    add_log(msg)
                    pending_buy = None

                elif buy_no_btn.clicked(pos) and pending_buy is not None:
                    add_log(f"{current_player['name']} skipped buying {board[pending_buy][1]}")
                    pending_buy = None

                # End turn
                elif endturn_btn.clicked(pos):
                    if pending_buy is None:  # must resolve pending buy first
                        current_idx = (current_idx + 1) % len(players)
                        add_log(f"{players[current_idx]['name']}'s turn")
                        turn_has_rolled = False
                    else:
                        add_log("Resolve the pending property buy first!")

        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
