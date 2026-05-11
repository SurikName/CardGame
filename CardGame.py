import pygame  # Import the pygame library for game development
import random   # Import random to shuffle the deck
import os       # Import os for constructing file paths

pygame.init()  # Initialise all pygame modules

#  Screen setup 
screen_width  = 1200  # Width of the game window in pixels
screen_height = 800   # Height of the game window in pixels
screen = pygame.display.set_mode((screen_width, screen_height))  # Create the display surface
pygame.display.set_caption("Card Battle - 2 Players")  # Set the window title


#  Button class (original, unchanged) 
class Button:
    def __init__(self, color, x, y, width, height, text=''):
        self.color  = color   # Background colour of the button
        self.x      = x       # Left edge x position
        self.y      = y       # Top edge y position
        self.width  = width   # Button width in pixels
        self.height = height  # Button height in pixels
        self.text   = text    # Label text displayed on the button

    def draw(self, screen, outline=None):
        # Draw the outline rectangle slightly larger than the button if provided
        if outline:
            pygame.draw.rect(screen, outline,
                             (self.x-2, self.y-2, self.width+4, self.height+4), 0)
        # Draw the main button rectangle
        pygame.draw.rect(screen, self.color,
                         (self.x, self.y, self.width, self.height), 0)
        # Render and centre the label text on the button
        if self.text != '':
            font = pygame.font.SysFont('comicsans', 60)  # Use Comic Sans at size 60
            text = font.render(self.text, 1, (0, 0, 0))  # Render text in black
            screen.blit(text, (
                self.x + (self.width  / 2 - text.get_width()  / 2),  # Centre horizontally
                self.y + (self.height / 2 - text.get_height() / 2)   # Centre vertically
            ))

    def isOver(self, pos):
        # Return True if the mouse position is within the button bounds
        if self.x < pos[0] < self.x + self.width and self.y < pos[1] < self.y + self.height:
            return True
        return False


#  Game state tracker 
current_state = "menu"  # Possible states: 'menu', 'game', 'how_to_play'

#  Card image loading (original loading code, untouched) 
card_images = {}  # Dictionary mapping (suit, rank) tuples to scaled pygame surfaces
suits = ['c', 'd', 'h', 's']  # Clubs, Diamonds, Hearts, Spades
ranks = ['01','02','03','04','05','06','07','08','09','10','11','12','13']  # Ace through King

for suit in suits:             # Loop over each suit
    for rank in ranks:         # Loop over each rank within the suit
        image_path     = os.path.join('cards/', f'{suit}{rank}.png')   # Build the file path
        original_image = pygame.image.load(image_path)                  # Load the card image from disc
        scaled_image   = pygame.transform.scale(original_image, (112, 150))  # Scale to a uniform size
        card_images[(suit, rank)] = scaled_image  # Store in the dictionary keyed by (suit, rank)

#  Game constants (original values kept) 
num_players      = 2   # Total number of players in the game
cards_per_player = 5   # Number of cards dealt to each player

CARD_W, CARD_H = 112, 150  # Width and height of each card surface in pixels
GAP            = 10         # Pixel gap between adjacent cards in a hand
# Total pixel width occupied by one player's full hand
HAND_W = cards_per_player * CARD_W + (cards_per_player - 1) * GAP
# X coordinate so the hand is horizontally centred on the screen
HAND_X = (screen_width - HAND_W) // 2   # Equals 300 px for these settings

# Vertical positions for each player's hand
P2_Y = 38   # Top edge of Player 2's card row
P1_Y = 540  # Top edge of Player 1's card row

# Vertical midpoint of the battle zone between the two hands
MID = 370

#  Fonts 
font_title = pygame.font.SysFont('comicsans', 80, bold=True)  # Large title font for menus
font_big   = pygame.font.SysFont('comicsans', 48, bold=True)  # Bold font for round results
font_med   = pygame.font.SysFont('comicsans', 34)             # Medium font for labels
font_small = pygame.font.SysFont('comicsans', 27)             # Small font for hints and instructions


#  Deck and dealing helpers 
def new_game():
    """Shuffle a fresh 52-card deck and deal cards_per_player cards to each player."""
    deck = [(s, r) for s in suits for r in ranks]  # Build a full 52-card deck
    random.shuffle(deck)                             # Shuffle in place
    p = {}                                           # Empty dictionary for player hands
    for i in range(num_players):                     # Deal to each player in turn
        p[i] = [deck.pop() for _ in range(cards_per_player)]  # Pop cards off the top
    return p  # Return the dictionary of hands


#  Card value and display helpers 
def card_value(rank):
    """Return the numeric battle value of a card rank; Ace is treated as high (14)."""
    v = int(rank)         # Convert the string rank to an integer
    return 14 if v == 1 else v  # Ace (01) is worth 14; all others are face value

# Human-readable labels for special ranks
RANK_LABEL = {'01': 'A', '11': 'J', '12': 'Q', '13': 'K'}


def card_name(card):
    s, r = card  # Unpack the (suit, rank) tuple
    return f"{RANK_LABEL.get(r, str(int(r)))}"  # Format rank and suit symbol


#  Mutable game state variables 
players   = new_game()         # Deal the first game immediately
selected  = [None, None]       # Card index currently chosen by each player this round
played    = [set(), set()]      # Sets of card indices already used in previous rounds
scores    = [0, 0]             # Win counts for [Player 1, Player 2]
round_num = 0                  # Number of rounds completed so far
round_msg = ""                 # Message shown after a round resolves (empty while selecting)
game_over = False              # True once all rounds have been played


#  State reset helpers 
def reset_round():
    """Clear the current-round selections and message, ready for the next round."""
    global selected, round_msg  # Modify the module-level variables
    selected  = [None, None]    # Neither player has selected a card yet
    round_msg = ""              # Clear any displayed round result


def reset_game():
    """Deal a brand-new game and reset all scores and round counters."""
    global players, selected, played, scores, round_num, round_msg, game_over
    players   = new_game()      # Fresh deck and fresh hands
    selected  = [None, None]    # Clear selections
    played    = [set(), set()]  # No cards have been played yet
    scores    = [0, 0]          # Reset the scoreboard
    round_num = 0               # Start back at round 1
    round_msg = ""              # No message to display
    game_over = False           # Game is active again


def do_battle():
    """Compare the two selected cards, update scores, and set the round message."""
    global round_msg, game_over, scores, round_num
    c1 = players[0][selected[0]]  # Card chosen by Player 1
    c2 = players[1][selected[1]]  # Card chosen by Player 2
    v1 = card_value(c1[1])        # Numeric value of Player 1's card
    v2 = card_value(c2[1])        # Numeric value of Player 2's card
    played[0].add(selected[0])    # Mark Player 1's card as used
    played[1].add(selected[1])    # Mark Player 2's card as used
    round_num += 1                # Increment the round counter
    # Determine and record the round winner
    if   v1 > v2: round_msg = "Player 1 wins the round!";  scores[0] += 1  # P1 wins
    elif v2 > v1: round_msg = "Player 2 wins the round!";  scores[1] += 1  # P2 wins
    else:         round_msg = "Round is a Tie!"                              # Draw
    # Check whether all rounds have now been completed
    if round_num >= cards_per_player:
        game_over = True  # Flag the game as finished


#  Buttons 
# Main menu buttons (original positions preserved)
startButton  = Button((0,   255,   0), 400, 150, 400, 100, 'Start')      # Green start button
howToButton  = Button((0,     0, 255), 400, 300, 400, 100, 'How to play') # Blue help button
quitButton   = Button((255,   0,   0), 400, 450, 400, 100, 'Quit')        # Red quit button

# In-game action buttons
battleButton    = Button((255, 215,   0), 450, MID + 25, 300, 80, 'Battle!')    # Gold - triggers comparison
nextRoundButton = Button((0,   200,   0), 420, MID + 25, 360, 80, 'Next Round') # Green - advances to next round
newGameButton   = Button((0,   180, 220), 800, MID + 300, 360, 80, 'New Game')   # Cyan - restarts after game over

# Menu navigation button shown during gameplay
menuButton = Button((100, 100, 100), 30, P1_Y + 168, 220, 80, 'Menu')

# Back button used on the how-to-play screen
backButton = Button((100, 100, 100), 30, 700, 200, 80, 'Back')


#  Layout utility 
def blit_centred(surf, cx, cy):
    """Blit a surface so its centre lands at (cx, cy)."""
    screen.blit(surf, (cx - surf.get_width() // 2, cy - surf.get_height() // 2))


#  Hand drawing 
def draw_hand(player_idx):
    """Draw all five cards for the given player, highlighting the selected one."""
    base_y = P2_Y if player_idx == 1 else P1_Y  # Choose the correct vertical position
    sel    = selected[player_idx]                # Currently selected card index (or None)

    for i, card in enumerate(players[player_idx]):  # Iterate over each card in the hand
        cx = HAND_X + i * (CARD_W + GAP)  # Calculate the left edge x position of this card

        if i in played[player_idx]:
            # Card has already been played - draw it darkened to show it is used
            screen.blit(card_images[card], (cx, base_y))        # Draw the card normally first
            overlay = pygame.Surface((CARD_W, CARD_H), pygame.SRCALPHA)  # Create a transparent overlay
            overlay.fill((0, 0, 0, 160))                          # Fill it with semi-transparent black
            screen.blit(overlay, (cx, base_y))                    # Blit the overlay on top
        else:
            # Card is still available - lift it slightly upward if it is the selected one
            lift = -20 if sel == i else 0            # Selected cards rise 20 px above the baseline
            screen.blit(card_images[card], (cx, base_y + lift))  # Draw the card at its position
            if sel == i:
                # Draw a bright yellow highlight border around the selected card
                pygame.draw.rect(screen, (255, 255, 0),
                                 (cx - 4, base_y + lift - 4, CARD_W + 8, CARD_H + 8), 4)


def card_at(player_idx, pos):
    """Return the index of whichever card the mouse is hovering over, or None."""
    base_y = P2_Y if player_idx == 1 else P1_Y  # Correct row for this player
    sel    = selected[player_idx]                 # Current selection (affects lift)
    for i in range(cards_per_player):             # Check each card position
        if i in played[player_idx]:
            continue  # Skip cards that have already been played
        cx   = HAND_X + i * (CARD_W + GAP)      # Left edge of card i
        lift = -20 if sel == i else 0             # Account for the selection lift
        # Check whether the click position falls within this card's bounding box
        if cx <= pos[0] <= cx + CARD_W and base_y + lift <= pos[1] <= base_y + lift + CARD_H:
            return i  # Return the matched card index
    return None  # No card was clicked


#  Screen draw functions 
def draw_menu():
    """Render the main menu screen."""
    screen.fill((0, 100, 0))  # Dark green background
    title = font_title.render("CARD BATTLE", 1, (255, 215, 0))  # Gold title text
    blit_centred(title, screen_width // 2, 65)                   # Centre near the top
    sub = font_med.render("2 Players", 1, (200, 255, 200))       # Subtitle in light green
    blit_centred(sub, screen_width // 2, 125)                    # Just below the title
    startButton.draw(screen, (0, 0, 0))   # Draw the Start button with a black outline
    howToButton.draw(screen, (0, 0, 0))   # Draw the How To Play button
    quitButton.draw(screen,  (0, 0, 0))   # Draw the Quit button


def draw_game():
    """Render the main gameplay screen with both hands, the battle zone, and buttons."""
    screen.fill((0, 128, 0))  # Standard green felt background

    #  Player 2 label - sits above P2's card row 
    p2_lbl = font_med.render("PLAYER 2", 1, (255, 180, 180))       # Soft red label
    blit_centred(p2_lbl, screen_width // 2, P2_Y - 18)              # Just above the card row

    #  Player 2's hand 
    draw_hand(1)  # Draw all five of Player 2's cards at the top of the screen

    #  Score and round counter - shown between the two hands 
    sc = font_med.render(
        f"Round {min(round_num + 1, cards_per_player)}/{cards_per_player}"
        f"     P1: {scores[0]}   -   P2: {scores[1]}", 1, (255, 255, 100))  # Yellow text
    blit_centred(sc, screen_width // 2, P2_Y + CARD_H + 28)  # Directly below the P2 cards

    #  Player 1's hand 
    draw_hand(0)  # Draw all five of Player 1's cards at the bottom of the screen

    #  Player 1 label - sits above P1's card row 
    p1_lbl = font_med.render("PLAYER 1", 1, (180, 255, 180))       # Soft green label
    blit_centred(p1_lbl, screen_width // 2, P1_Y - 22)              # Just above the card row

    #  Battle zone - middle area between the two hands 
    if not round_msg:
        # Neither player has pressed Battle yet - show selection guidance
        if   selected[0] is None and selected[1] is None:
            hint = "Both players: click one of your cards to select it"  # Neither has chosen
        elif selected[0] is None:
            hint = "Player 1 - click one of your cards"   # P1 still needs to pick
        elif selected[1] is None:
            hint = "Player 2 - click one of your cards"   # P2 still needs to pick
        else:
            # Both have chosen - confirm their selections before battling
            hint = (f"P1: {card_name(players[0][selected[0]])}   "
                    f"vs   P2: {card_name(players[1][selected[1]])}")
        hint_surf = font_small.render(hint, 1, (255, 255, 200))    # Pale yellow hint text
        blit_centred(hint_surf, screen_width // 2, MID - 20)       # Centred in the battle zone

        # Only show the Battle button once both players have made their selection
        if selected[0] is not None and selected[1] is not None:
            battleButton.draw(screen, (0, 0, 0))  # Draw Battle button with black outline

    else:
        # A round has just resolved - display the outcome
        c1_name = card_name(players[0][selected[0]])  # Name of Player 1's played card
        c2_name = card_name(players[1][selected[1]])  # Name of Player 2's played card

        # Show which cards were played this round
        played_txt = font_small.render(
            f"P1 played {c1_name}   vs   P2 played {c2_name}", 1, (210, 210, 210))  # Light grey
        blit_centred(played_txt, screen_width // 2, MID - 75)  # Above the result text

        # Colour-code the round result message
        col = (255, 215,   0) if "Player 1" in round_msg else \
              (255, 120, 120) if "Player 2" in round_msg else \
              (200, 200, 200)   # Gold for P1 win, pink for P2 win, grey for tie
        res_surf = font_big.render(round_msg, 1, col)            # Render the result string
        blit_centred(res_surf, screen_width // 2, MID - 30)      # Centre it in the zone

        if game_over:
            # All rounds are done - calculate and display the final winner
            if   scores[0] > scores[1]: final, fc = f"PLAYER 1 WINS!  ({scores[0]}-{scores[1]})", (255, 215, 0)
            elif scores[1] > scores[0]: final, fc = f"PLAYER 2 WINS!  ({scores[1]}-{scores[0]})", (255, 120, 120)
            else:                       final, fc = f"IT'S A DRAW!  ({scores[0]}-{scores[1]})",    (200, 200, 200)
            fin_surf = font_big.render(final, 1, fc)             # Render the final result
            blit_centred(fin_surf, screen_width // 2, MID + 35)  # Below the round result
            newGameButton.draw(screen, (0, 0, 0))                # Offer a fresh game
        else:
            # Game is still going - let players advance to the next round
            nextRoundButton.draw(screen, (0, 0, 0))  # Draw Next Round button

    #  Persistent menu button 
    menuButton.draw(screen, (0, 0, 0))  # Always visible so players can return to the menu


def draw_how_to_play():
    """Render the how-to-play instructions screen."""
    screen.fill((240, 240, 240))  # Light grey background for readability
    title_font = pygame.font.SysFont('comicsans', 56, bold=True)  # Larger bold font for the title
    title = title_font.render("How to Play", 1, (0, 80, 0))       # Dark green title
    blit_centred(title, screen_width // 2, 55)                     # Centre near the top

    # Instruction lines displayed one per row
    lines = [
        "1. Each player gets 5 cards, all face-up.",
        "2. Player 1 sits at the BOTTOM; Player 2 at the TOP.",
        "3. Each round: both players click one of their cards.",
        "4. Press  BATTLE!  - the higher card wins the round.",
        "5. Used cards are darkened so you can track them.",
        "6. After 5 rounds, most round-wins takes the game!",
        "",
        "Card Values (low  ->  high):",
        "   2   3   4   5   6   7   8   9   10   J   Q   K   A",
        "",
        "Tip: save your highest cards for the right moment!",
    ]
    y = 110  # Starting y for the first instruction line
    for line in lines:
        surf = font_small.render(line, 1, (30, 30, 30))  # Dark text on light background
        screen.blit(surf, (70, y))                        # Left-aligned with a small margin
        y += 50  # Move down 50 px before the next line

    backButton.draw(screen, (0, 0, 0))  # Back button to return to the menu


#  Main game loop 
running = True          # Flag that keeps the loop alive
while running:
    pos = pygame.mouse.get_pos()  # Fetch the current mouse cursor position each frame

    for event in pygame.event.get():  # Process all pending events
        if event.type == pygame.QUIT:  # User closed the window
            running = False            # Exit the loop cleanly

        if event.type == pygame.MOUSEBUTTONDOWN:  # A mouse button was pressed

            if current_state == 'menu':
                if startButton.isOver(pos):     # Start button clicked
                    reset_game()                # Deal fresh cards and reset state
                    current_state = 'game'      # Switch to the gameplay screen
                if howToButton.isOver(pos):     # How To Play button clicked
                    current_state = 'how_to_play'  # Switch to the instructions screen
                if quitButton.isOver(pos):      # Quit button clicked
                    running = False             # End the main loop

            elif current_state == 'game':
                if menuButton.isOver(pos):       # Menu button clicked during gameplay
                    current_state = 'menu'       # Return to the main menu

                if not round_msg:
                    # Selection phase - let each player pick a card
                    for p in range(2):           # Check both players
                        idx = card_at(p, pos)    # Find which card (if any) was clicked
                        if idx is not None:
                            selected[p] = idx    # Register the selection for this player
                    # If both players have selected, check whether Battle was clicked
                    if selected[0] is not None and selected[1] is not None:
                        if battleButton.isOver(pos):
                            do_battle()          # Resolve the round
                else:
                    # Result phase - allow advancing or restarting
                    if not game_over and nextRoundButton.isOver(pos):
                        reset_round()            # Clear selections for the next round
                    if game_over and newGameButton.isOver(pos):
                        reset_game()             # Start a completely fresh game

            elif current_state == 'how_to_play':
                if backButton.isOver(pos):       # Back button clicked on instructions screen
                    current_state = 'menu'       # Return to the main menu

    #  Render the current state 
    screen.fill((0, 128, 0))            # Clear the screen with the green felt colour
    if   current_state == 'menu':         draw_menu()          # Draw the main menu
    elif current_state == 'game':         draw_game()          # Draw the gameplay screen
    elif current_state == 'how_to_play':  draw_how_to_play()   # Draw the instructions

    pygame.display.flip()  # Push the completed frame to the display

pygame.quit()  # Cleanly shut down pygame when the loop exits