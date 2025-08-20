import pygame
import numpy as np
import random
import time
import os
from pygame import gfxdraw
from pygame import mixer

# Initialize Pygame and Mixer
pygame.init()
mixer.init()

# Constants
ROWS = 6
COLS = 7
SQUARE_SIZE = 100
RADIUS = int(SQUARE_SIZE / 2 - 8)
WIDTH = COLS * SQUARE_SIZE + 300  # Added extra width for UI elements
HEIGHT = (ROWS + 2) * SQUARE_SIZE + 50
SIZE = (WIDTH, HEIGHT)
BOARD_OFFSET_Y = SQUARE_SIZE
UI_OFFSET_X = COLS * SQUARE_SIZE + 50  # X position for UI elements

# Updated color scheme
DARK_GRAY = (30, 30, 30)
LIGHT_BLUE = (70, 130, 180)
BLACK = (0, 0, 0)
RED = (220, 60, 60)
YELLOW = (255, 215, 0)
WHITE = (255, 255, 255)
TRANSPARENT = (255, 255, 255, 100)
GREEN = (50, 205, 50)
DARK_RED = (180, 40, 40)
BOARD_COLOR = (25, 25, 112)
GRID_COLOR = (70, 130, 180)
HOVER_COLOR = (100, 149, 237)

# Set up the display
screen = pygame.display.set_mode(SIZE)
pygame.display.set_caption("Connect Four")
title_font = pygame.font.SysFont("arial", 48, bold=True)
font = pygame.font.SysFont("arial", 30, bold=True)
button_font = pygame.font.SysFont("arial", 30, bold=True)

# Add new constants for AI difficulty
AI_DIFFICULTY = {
    "Easy": {"depth": 2, "use_q_learning": True, "use_minimax": False},
    "Medium": {"depth": 3, "use_q_learning": False, "use_minimax": True},
    "Hard": {"depth": 4, "use_q_learning": True, "use_minimax": True},
    "Expert": {"depth": 6, "use_q_learning": True, "use_minimax": True, "use_opening_book": True}
}

# Add opening book moves
OPENING_BOOK = {
    "start": [3],  # Center column is often a good opening move
    "response": {
        "3": [2, 4],  # If opponent plays center, play adjacent columns
        "2": [3, 4],  # If opponent plays left of center, play center or right
        "4": [2, 3]   # If opponent plays right of center, play center or left
    }
}

# Sound effects
def create_default_sound():
    # Create a simple beep sound
    sample_rate = 44100
    duration = 0.1  # seconds
    frequency = 440  # Hz (A4 note)
    
    # Generate a simple sine wave
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    sound_array = np.sin(2 * np.pi * frequency * t)
    
    # Convert to 16-bit integer
    sound_array = (sound_array * 32767).astype(np.int16)
    
    # Create a Sound object from the array
    return mixer.Sound(buffer=sound_array.tobytes())

def load_sounds():
    global drop_sound, win_sound, draw_sound, background_music
    
    # Create default sounds
    drop_sound = create_default_sound()
    win_sound = create_default_sound()
    draw_sound = create_default_sound()
    
    # Try to load custom sounds if they exist
    try:
        if os.path.exists('sounds'):
            if os.path.exists('sounds/drop.wav'):
                drop_sound = mixer.Sound('sounds/drop.wav')
            if os.path.exists('sounds/win.wav'):
                win_sound = mixer.Sound('sounds/win.wav')
            if os.path.exists('sounds/draw.wav'):
                draw_sound = mixer.Sound('sounds/draw.wav')
            if os.path.exists('sounds/background.mp3'):
                mixer.music.load('sounds/background.mp3')
                mixer.music.set_volume(0.5)  # Set volume to 50%
    except Exception as e:
        print(f"Error loading sound files: {e}")
        print("Using default sounds instead.")

# Play background music
def play_background_music():
    try:
        mixer.music.play(-1)  # -1 means loop indefinitely
    except:
        print("Could not play background music")

# Stop background music
def stop_background_music():
    try:
        mixer.music.stop()
    except:
        print("Could not stop background music")

# Board initialization
def create_board():
    return np.zeros((ROWS, COLS), dtype=int)

# Drop a piece
def drop_piece(board, row, col, piece):
    board[row][col] = piece

# Check if a column is valid
def is_valid_location(board, col):
    return board[0][col] == 0

# Get the next open row
def get_next_open_row(board, col):
    for r in range(ROWS-1, -1, -1):
        if board[r][col] == 0:
            return r
    return None

# Check for a win
def winning_move(board, piece):
    # Horizontal
    for c in range(COLS-3):
        for r in range(ROWS):
            if all(board[r][c+i] == piece for i in range(4)):
                return [(r, c+i) for i in range(4)]
    # Vertical
    for c in range(COLS):
        for r in range(ROWS-3):
            if all(board[r+i][c] == piece for i in range(4)):
                return [(r+i, c) for i in range(4)]
    # Positive diagonal
    for c in range(COLS-3):
        for r in range(ROWS-3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                return [(r+i, c+i) for i in range(4)]
    # Negative diagonal
    for c in range(COLS-3):
        for r in range(3, ROWS):
            if all(board[r-i][c+i] == piece for i in range(4)):
                return [(r-i, c+i) for i in range(4)]
    return []

# Evaluate the board for minimax
def evaluate_board(board, piece):
    opponent = 1 if piece == 2 else 2
    score = 0
    
    # Check for wins
    if winning_move(board, piece):
        return 1000
    if winning_move(board, opponent):
        return -1000
    
    # Evaluate horizontal
    for r in range(ROWS):
        for c in range(COLS-3):
            window = board[r][c:c+4].tolist()
            if window.count(piece) == 3 and window.count(0) == 1:
                score += 50
            elif window.count(piece) == 2 and window.count(0) == 2:
                score += 10
            if window.count(opponent) == 3 and window.count(0) == 1:
                score -= 50
            elif window.count(opponent) == 2 and window.count(0) == 2:
                score -= 10
    
    # Evaluate vertical
    for c in range(COLS):
        for r in range(ROWS-3):
            window = board[r:r+4, c].tolist()
            if window.count(piece) == 3 and window.count(0) == 1:
                score += 50
            elif window.count(piece) == 2 and window.count(0) == 2:
                score += 10
            if window.count(opponent) == 3 and window.count(0) == 1:
                score -= 50
            elif window.count(opponent) == 2 and window.count(0) == 2:
                score -= 10
    
    return score

# Minimax with alpha-beta pruning
def minimax(board, depth, alpha, beta, maximizing_player):
    if depth == 0 or winning_move(board, 1) or winning_move(board, 2) or np.all(board != 0):
        return evaluate_board(board, 2), None
    
    valid_cols = [col for col in range(COLS) if is_valid_location(board, col)]
    if not valid_cols:
        return 0, None
    
    if maximizing_player:
        max_eval = -float('inf')
        best_col = random.choice(valid_cols)
        for col in valid_cols:
            row = get_next_open_row(board, col)
            temp_board = board.copy()
            drop_piece(temp_board, row, col, 2)
            eval_score, _ = minimax(temp_board, depth-1, alpha, beta, False)
            if eval_score > max_eval:
                max_eval = eval_score
                best_col = col
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval, best_col
    else:
        min_eval = float('inf')
        best_col = random.choice(valid_cols)
        for col in valid_cols:
            row = get_next_open_row(board, col)
            temp_board = board.copy()
            drop_piece(temp_board, row, col, 1)
            eval_score, _ = minimax(temp_board, depth-1, alpha, beta, True)
            if eval_score < min_eval:
                min_eval = eval_score
                best_col = col
            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return min_eval, best_col

# Check if a move wins or blocks opponent's near-win
def check_move_outcome(board, col, player, opponent):
    temp_board = board.copy()
    row = get_next_open_row(temp_board, col)
    if row is not None:
        temp_board[row][col] = player
        if winning_move(temp_board, player):
            return "win"
        temp_opponent = 1 if player == 2 else 2
        if winning_move(temp_board, opponent):
            return "block"
        # Check for near-wins (three in a row with open slot)
        for c in range(COLS-2):
            for r in range(ROWS):
                if (temp_board[r][c:c+3].tolist() == [opponent]*3 and
                    c+3 < COLS and temp_board[r][c+3] == 0):
                    return "block_near"
        for c in range(COLS):
            for r in range(ROWS-2):
                if (temp_board[r:r+3,c].tolist() == [opponent]*3 and
                    r-1 >= 0 and temp_board[r-1][c] == 0):
                    return "block_near"
    return None

# Draw the start screen
def draw_start_screen():
    # Create gradient background
    for y in range(HEIGHT):
        color = (25, 25, 112 + int(50 * y / HEIGHT))
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))
    
    # Add a subtle pattern
    for i in range(0, WIDTH, 20):
        for j in range(0, HEIGHT, 20):
            pygame.draw.circle(screen, (*WHITE, 10), (i, j), 2)
    
    title = title_font.render("Connect Four", True, WHITE)
    title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/6))
    
    # Add shadow effect
    shadow = title_font.render("Connect Four", True, (*BLACK, 100))
    shadow_rect = shadow.get_rect(center=(WIDTH/2 + 2, HEIGHT/6 + 2))
    screen.blit(shadow, shadow_rect)
    screen.blit(title, title_rect)
    
    # Stylized buttons
    ai_text = button_font.render("Play vs AI", True, WHITE)
    ai_rect = ai_text.get_rect(center=(WIDTH/2, HEIGHT/3))
    pygame.draw.rect(screen, GREEN, (ai_rect.x-20, ai_rect.y-10, ai_rect.width+40, ai_rect.height+20), border_radius=15)
    pygame.draw.rect(screen, (*WHITE, 50), (ai_rect.x-20, ai_rect.y-10, ai_rect.width+40, ai_rect.height+20), 2, border_radius=15)
    screen.blit(ai_text, ai_rect)
    
    mp_text = button_font.render("Multiplayer", True, WHITE)
    mp_rect = mp_text.get_rect(center=(WIDTH/2, HEIGHT/3 + 80))
    pygame.draw.rect(screen, LIGHT_BLUE, (mp_rect.x-20, mp_rect.y-10, mp_rect.width+40, mp_rect.height+20), border_radius=15)
    pygame.draw.rect(screen, (*WHITE, 50), (mp_rect.x-20, mp_rect.y-10, mp_rect.width+40, mp_rect.height+20), 2, border_radius=15)
    screen.blit(mp_text, mp_rect)
    
    pygame.display.update()
    return ai_rect, mp_rect

# Draw the scoreboard
def draw_scoreboard(scores):
    score_text = font.render(f"Red: {scores['player1']} | Yellow: {scores['player2']} | Draws: {scores['draws']}", True, WHITE)
    score_rect = score_text.get_rect(center=(WIDTH/2, SQUARE_SIZE/4))
    pygame.draw.rect(screen, (*BLACK, 150), (score_rect.x-10, score_rect.y-5, score_rect.width+20, score_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (score_rect.x-10, score_rect.y-5, score_rect.width+20, score_rect.height+10), 2, border_radius=10)
    screen.blit(score_text, score_rect)

# Draw the board
def draw_board(board, status, scores, hover_col=None, win_positions=None):
    # Create gradient background
    for y in range(HEIGHT):
        color = (25, 25, 112 + int(50 * y / HEIGHT))
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))
    
    # Draw board with 3D effect
    for c in range(COLS):
        for r in range(ROWS):
            # Draw cell with 3D effect
            cell_rect = pygame.Rect(c*SQUARE_SIZE, r*SQUARE_SIZE + BOARD_OFFSET_Y, SQUARE_SIZE, SQUARE_SIZE)
            pygame.draw.rect(screen, BOARD_COLOR, cell_rect, border_radius=10)
            pygame.draw.rect(screen, GRID_COLOR, cell_rect, 2, border_radius=10)
            
            # Draw circle with shadow
            center = (int(c*SQUARE_SIZE + SQUARE_SIZE/2), int(r*SQUARE_SIZE + SQUARE_SIZE/2 + BOARD_OFFSET_Y))
            pygame.draw.circle(screen, (*BLACK, 100), (center[0]+2, center[1]+2), RADIUS)
            pygame.draw.circle(screen, BLACK, center, RADIUS)
    
    # Draw pieces with 3D effect
    for c in range(COLS):
        for r in range(ROWS):
            if board[r][c] == 1:
                center = (int(c*SQUARE_SIZE + SQUARE_SIZE/2), int(r*SQUARE_SIZE + SQUARE_SIZE/2 + BOARD_OFFSET_Y))
                # Draw shadow
                pygame.draw.circle(screen, (*RED, 100), (center[0]+2, center[1]+2), RADIUS)
                # Draw main piece
                gfxdraw.filled_circle(screen, center[0], center[1], RADIUS, RED)
                gfxdraw.aacircle(screen, center[0], center[1], RADIUS, RED)
                # Draw highlight
                pygame.draw.circle(screen, (*WHITE, 50), (center[0]-RADIUS//3, center[1]-RADIUS//3), RADIUS//3)
            elif board[r][c] == 2:
                center = (int(c*SQUARE_SIZE + SQUARE_SIZE/2), int(r*SQUARE_SIZE + SQUARE_SIZE/2 + BOARD_OFFSET_Y))
                # Draw shadow
                pygame.draw.circle(screen, (*YELLOW, 100), (center[0]+2, center[1]+2), RADIUS)
                # Draw main piece
                gfxdraw.filled_circle(screen, center[0], center[1], RADIUS, YELLOW)
                gfxdraw.aacircle(screen, center[0], center[1], RADIUS, YELLOW)
                # Draw highlight
                pygame.draw.circle(screen, (*WHITE, 50), (center[0]-RADIUS//3, center[1]-RADIUS//3), RADIUS//3)
    
    # Draw hover effect with glow
    if hover_col is not None and is_valid_location(board, hover_col):
        color = RED if status == "Player 1's Turn" else YELLOW
        center = (int(hover_col*SQUARE_SIZE + SQUARE_SIZE/2), int(SQUARE_SIZE/2))
        # Draw glow effect
        for radius in range(RADIUS+5, RADIUS-5, -1):
            alpha = int(100 * (1 - (RADIUS+5 - radius)/10))
            pygame.draw.circle(screen, (*color, alpha), center, radius)
        # Draw main hover piece
        pygame.draw.circle(screen, (*color, 100), center, RADIUS)
    
    # Draw UI elements on the right side
    # Draw scoreboard with gradient background at the top
    score_y = SQUARE_SIZE/4 + 75  # Moved 2cm down
    score_spacing = 40  # Space between score lines
    
    # Draw "Scoreboard" title
    title_text = font.render("Scoreboard", True, WHITE)
    title_rect = title_text.get_rect(center=(UI_OFFSET_X + 100, score_y))
    pygame.draw.rect(screen, (*BLACK, 150), (title_rect.x-10, title_rect.y-5, title_rect.width+20, title_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (title_rect.x-10, title_rect.y-5, title_rect.width+20, title_rect.height+10), 2, border_radius=10)
    screen.blit(title_text, title_rect)
    
    # Draw Red score
    red_text = font.render(f"Red: {scores['player1']}", True, RED)
    red_rect = red_text.get_rect(center=(UI_OFFSET_X + 100, score_y + score_spacing))
    pygame.draw.rect(screen, (*BLACK, 150), (red_rect.x-10, red_rect.y-5, red_rect.width+20, red_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (red_rect.x-10, red_rect.y-5, red_rect.width+20, red_rect.height+10), 2, border_radius=10)
    screen.blit(red_text, red_rect)
    
    # Draw Yellow score
    yellow_text = font.render(f"Yellow: {scores['player2']}", True, YELLOW)
    yellow_rect = yellow_text.get_rect(center=(UI_OFFSET_X + 100, score_y + score_spacing*2))
    pygame.draw.rect(screen, (*BLACK, 150), (yellow_rect.x-10, yellow_rect.y-5, yellow_rect.width+20, yellow_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (yellow_rect.x-10, yellow_rect.y-5, yellow_rect.width+20, yellow_rect.height+10), 2, border_radius=10)
    screen.blit(yellow_text, yellow_rect)
    
    # Draw Draws score
    draw_text = font.render(f"Draws: {scores['draws']}", True, WHITE)
    draw_rect = draw_text.get_rect(center=(UI_OFFSET_X + 100, score_y + score_spacing*3))
    pygame.draw.rect(screen, (*BLACK, 150), (draw_rect.x-10, draw_rect.y-5, draw_rect.width+20, draw_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (draw_rect.x-10, draw_rect.y-5, draw_rect.width+20, draw_rect.height+10), 2, border_radius=10)
    screen.blit(draw_text, draw_rect)
    
    # Draw status with gradient background in the center
    text = font.render(status, True, WHITE)
    text_rect = text.get_rect(center=(UI_OFFSET_X + 100, HEIGHT/2))
    pygame.draw.rect(screen, (*BLACK, 150), (text_rect.x-10, text_rect.y-5, text_rect.width+20, text_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (text_rect.x-10, text_rect.y-5, text_rect.width+20, text_rect.height+10), 2, border_radius=10)
    screen.blit(text, text_rect)
    
    # Draw restart button at the bottom
    home_rect, restart_rect = draw_restart_button()
    
    pygame.display.update()
    return home_rect, restart_rect

# Draw restart button
def draw_restart_button():
    # Draw home button
    home_text = button_font.render("Home", True, WHITE)
    home_rect = home_text.get_rect(center=(UI_OFFSET_X + 100, HEIGHT - SQUARE_SIZE - 150))  # Position above restart button
    pygame.draw.rect(screen, LIGHT_BLUE, (home_rect.x-20, home_rect.y-10, home_rect.width+40, home_rect.height+20), border_radius=15)
    pygame.draw.rect(screen, (*WHITE, 50), (home_rect.x-20, home_rect.y-10, home_rect.width+40, home_rect.height+20), 2, border_radius=15)
    screen.blit(home_text, home_rect)
    
    # Draw restart button
    restart_text = button_font.render("Restart", True, WHITE)
    restart_rect = restart_text.get_rect(center=(UI_OFFSET_X + 100, HEIGHT - SQUARE_SIZE - 75))
    pygame.draw.rect(screen, LIGHT_BLUE, (restart_rect.x-20, restart_rect.y-10, restart_rect.width+40, restart_rect.height+20), border_radius=15)
    pygame.draw.rect(screen, (*WHITE, 50), (restart_rect.x-20, restart_rect.y-10, restart_rect.width+40, restart_rect.height+20), 2, border_radius=15)
    screen.blit(restart_text, restart_rect)
    
    return home_rect, restart_rect

# Draw restart dialog
def draw_restart_dialog():
    dialog_rect = pygame.Rect(WIDTH/4, HEIGHT/3 - SQUARE_SIZE/2, WIDTH/2, HEIGHT/3)
    pygame.draw.rect(screen, (*BLACK, 200), dialog_rect, border_radius=15)
    pygame.draw.rect(screen, (*WHITE, 50), dialog_rect, 2, border_radius=15)
    
    text = font.render("Play Again?", True, WHITE)
    text_rect = text.get_rect(center=(WIDTH/2, HEIGHT/3 - SQUARE_SIZE/2 + 50))
    screen.blit(text, text_rect)
    
    yes_text = button_font.render("Yes", True, WHITE)
    yes_rect = yes_text.get_rect(center=(WIDTH/2 - 80, HEIGHT/3 - SQUARE_SIZE/2 + 120))
    pygame.draw.rect(screen, GREEN, (yes_rect.x-10, yes_rect.y-5, yes_rect.width+20, yes_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (yes_rect.x-10, yes_rect.y-5, yes_rect.width+20, yes_rect.height+10), 2, border_radius=10)
    screen.blit(yes_text, yes_rect)
    
    no_text = button_font.render("No", True, WHITE)
    no_rect = no_text.get_rect(center=(WIDTH/2 + 80, HEIGHT/3 - SQUARE_SIZE/2 + 120))
    pygame.draw.rect(screen, DARK_RED, (no_rect.x-10, no_rect.y-5, no_rect.width+20, no_rect.height+10), border_radius=10)
    pygame.draw.rect(screen, (*WHITE, 50), (no_rect.x-10, no_rect.y-5, no_rect.width+20, no_rect.height+10), 2, border_radius=10)
    screen.blit(no_text, no_rect)
    
    pygame.display.update()
    return yes_rect, no_rect

# Board state to string for Q-table
def board_to_state(board):
    return ''.join(map(str, board.flatten()))

# Q-learning Agent
class QLearningAgent:
    def __init__(self, difficulty="Medium", learning_rate=0.2, discount_factor=0.95, exploration_rate=0.5, exploration_decay=0.9997, min_exploration=0.01):
        self.q_table = {}
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.exploration_decay = exploration_decay
        self.min_exploration = min_exploration
        self.difficulty = difficulty
        self.settings = AI_DIFFICULTY[difficulty]
        self.move_count = 0

    def get_action(self, board, opponent=1):
        # Check opening book for Expert difficulty
        if self.settings.get("use_opening_book", False):
            if self.move_count < 2:  # Only use opening book for first two moves
                if self.move_count == 0:
                    return OPENING_BOOK["start"][0]
                else:
                    # Find opponent's last move
                    for col in range(COLS):
                        if board[0][col] != 0:
                            if str(col) in OPENING_BOOK["response"]:
                                return OPENING_BOOK["response"][str(col)][0]
        
        # Use minimax for higher difficulties
        if self.settings["use_minimax"]:
            _, best_col = minimax(board, depth=self.settings["depth"], alpha=-float('inf'), beta=float('inf'), maximizing_player=True)
            if best_col is not None:
                return best_col
        
        # Use Q-learning for appropriate difficulties
        if self.settings["use_q_learning"]:
            state = board_to_state(board)
            if state not in self.q_table:
                self.q_table[state] = np.zeros(COLS)
            
            # Check for immediate win
            for col in range(COLS):
                if is_valid_location(board, col) and check_move_outcome(board, col, 2, opponent) == "win":
                    return col
            
            # Check for blocking opponent's win or near-win
            for col in range(COLS):
                if is_valid_location(board, col):
                    outcome = check_move_outcome(board, col, 2, opponent)
                    if outcome in ["block", "block_near"]:
                        return col
            
            if random.uniform(0, 1) < self.exploration_rate:
                valid_cols = [col for col in range(COLS) if is_valid_location(board, col)]
                return random.choice(valid_cols) if valid_cols else random.randint(0, COLS-1)
            else:
                valid_cols = [col for col in range(COLS) if is_valid_location(board, col)]
                if not valid_cols:
                    return random.randint(0, COLS-1)
                q_values = self.q_table[state]
                max_q = -float('inf')
                best_col = random.choice(valid_cols)
                for col in valid_cols:
                    if q_values[col] > max_q:
                        max_q = q_values[col]
                        best_col = col
                return best_col
        
        # Fallback to random moves for Easy difficulty
        valid_cols = [col for col in range(COLS) if is_valid_location(board, col)]
        return random.choice(valid_cols) if valid_cols else random.randint(0, COLS-1)

    def update_q_table(self, state, action, reward, next_state):
        if state not in self.q_table:
            self.q_table[state] = np.zeros(COLS)
        if next_state not in self.q_table:
            self.q_table[next_state] = np.zeros(COLS)
        old_q = self.q_table[state][action]
        next_max = np.max(self.q_table[next_state])
        self.q_table[state][action] = old_q + self.learning_rate * (reward + self.discount_factor * next_max - old_q)
        self.exploration_rate = max(self.min_exploration, self.exploration_rate * self.exploration_decay)

    def save_q_table(self, filename):
        np.save(filename, self.q_table)

    def load_q_table(self, filename):
        if os.path.exists(filename):
            self.q_table = np.load(filename, allow_pickle=True).item()
            return True
        return False

# Train the agent
def train_agent(agent, episodes=150000):
    print("Training AI...")
    for episode in range(episodes):
        board = create_board()
        player = random.choice([1, 2])
        opponent = QLearningAgent()  # Self-play every episode
        while True:
            state = board_to_state(board)
            if player == 1:
                col = opponent.get_action(board, opponent=2)
            else:
                col = agent.get_action(board, opponent=1)
            if is_valid_location(board, col):
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, player)
                next_state = board_to_state(board)
                reward = 0
                if winning_move(board, player):
                    reward = 1 if player == 2 else -1
                    if player == 2:
                        agent.update_q_table(state, col, reward, next_state)
                    break
                elif np.all(board != 0):
                    if player == 2:
                        agent.update_q_table(state, col, 0, next_state)
                    break
                else:
                    if player == 2:
                        outcome = check_move_outcome(board, col, 2, 1)
                        reward = 0.3 if outcome in ["block", "block_near"] else -0.01
                        agent.update_q_table(state, col, reward, next_state)
            player = 1 if player == 2 else 2
        if episode % (episodes // 100) == 0:
            print(f"Training AI... ({100 * episode // episodes}% complete)", end="\r")
    print("Training AI... (100% complete)")

# Add new function for difficulty selection screen
def draw_difficulty_screen():
    screen.fill(BLACK)
    
    # Create gradient background
    for y in range(HEIGHT):
        color = (25, 25, 112 + int(50 * y / HEIGHT))
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))
    
    title = font.render("Select AI Difficulty", True, WHITE)
    title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/6))
    screen.blit(title, title_rect)
    
    difficulty_buttons = {}
    y_pos = HEIGHT/3
    for difficulty in AI_DIFFICULTY.keys():
        text = button_font.render(difficulty, True, WHITE)
        rect = text.get_rect(center=(WIDTH/2, y_pos))
        pygame.draw.rect(screen, LIGHT_BLUE, (rect.x-20, rect.y-10, rect.width+40, rect.height+20), border_radius=15)
        pygame.draw.rect(screen, (*WHITE, 50), (rect.x-20, rect.y-10, rect.width+40, rect.height+20), 2, border_radius=15)
        screen.blit(text, rect)
        difficulty_buttons[difficulty] = rect
        y_pos += 80
    
    pygame.display.update()
    return difficulty_buttons

# Main game loop
def main():
    # Load sounds
    load_sounds()
    
    agent = QLearningAgent()
    q_table_file = "q_table.npy"
    print("Loading Q-table...")
    if not agent.load_q_table(q_table_file):
        train_agent(agent, episodes=150000)
        agent.save_q_table(q_table_file)
    print("Training complete. Starting game.")
    
    mode = None
    difficulty = None
    scores = {"player1": 0, "player2": 0, "draws": 0}
    
    while True:
        # Mode selection
        if mode is None:
            screen.fill(BLACK)  # Clear screen
            ai_rect, mp_rect = draw_start_screen()
            pygame.display.update()
            
            while mode is None:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        stop_background_music()
                        pygame.quit()
                        return
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        pos = event.pos
                        if ai_rect.collidepoint(pos):
                            mode = "vs_ai"
                            # Show difficulty selection screen
                            difficulty_buttons = draw_difficulty_screen()
                            while difficulty is None:
                                for event in pygame.event.get():
                                    if event.type == pygame.QUIT:
                                        stop_background_music()
                                        pygame.quit()
                                        return
                                    if event.type == pygame.MOUSEBUTTONDOWN:
                                        pos = event.pos
                                        for diff, rect in difficulty_buttons.items():
                                            if rect.collidepoint(pos):
                                                difficulty = diff
                                                agent = QLearningAgent(difficulty=difficulty)
                                                break
                            play_background_music()
                            break
                        elif mp_rect.collidepoint(pos):
                            mode = "multiplayer"
                            play_background_music()
                            break
        
        # Game setup
        board = create_board()
        game_over = False
        turn = 1
        status = "Player 1's Turn"
        hover_col = None
        win_positions = []
        show_restart_dialog = False
        screen.fill(BLACK)  # Clear screen
        home_rect, restart_rect = draw_board(board, status, scores)
        pygame.display.update()

        # Game loop
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    stop_background_music()
                    pygame.quit()
                    return
                    
                if event.type == pygame.MOUSEMOTION and not game_over:
                    posx = event.pos[0]
                    if posx < COLS * SQUARE_SIZE:  # Only check hover within board area
                        hover_col = int(posx // SQUARE_SIZE)
                        if 0 <= hover_col < COLS:  # Only update if within valid range
                            screen.fill(BLACK)  # Clear screen
                            home_rect, restart_rect = draw_board(board, status, scores, hover_col, win_positions)
                            pygame.display.update()
                        
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if show_restart_dialog:
                        pos = event.pos
                        yes_rect, no_rect = draw_restart_dialog()
                        if yes_rect.collidepoint(pos):
                            # Reset game but keep mode and scores
                            board = create_board()
                            game_over = False
                            turn = 1
                            status = "Player 1's Turn"
                            hover_col = None
                            win_positions = []
                            show_restart_dialog = False
                            screen.fill(BLACK)  # Clear screen
                            home_rect, restart_rect = draw_board(board, status, scores)
                            pygame.display.update()
                            break
                        elif no_rect.collidepoint(pos):
                            # Return to home screen instead of quitting
                            mode = None
                            difficulty = None
                            break
                    elif not game_over:
                        posx = event.pos[0]
                        if posx < COLS * SQUARE_SIZE:  # Only check clicks within board area
                            col = int(posx // SQUARE_SIZE)
                            if 0 <= col < COLS and is_valid_location(board, col):
                                row = get_next_open_row(board, col)
                                if mode == "vs_ai" and turn == 1 or mode == "multiplayer":
                                    drop_piece(board, row, col, turn)
                                    drop_sound.play()  # Play drop sound
                                    win_positions = winning_move(board, turn)
                                    if win_positions:
                                        status = f"Player {turn} Wins!"
                                        scores["player1" if turn == 1 else "player2"] += 1
                                        game_over = True
                                        show_restart_dialog = True
                                        win_sound.play()  # Play win sound
                                    elif np.all(board != 0):
                                        status = "Draw!"
                                        scores["draws"] += 1
                                        game_over = True
                                        show_restart_dialog = True
                                        draw_sound.play()  # Play draw sound
                                    else:
                                        turn = 2 if turn == 1 else 1
                                        status = f"Player {turn}'s Turn"
                                    screen.fill(BLACK)  # Clear screen
                                    home_rect, restart_rect = draw_board(board, status, scores, hover_col, win_positions)
                                    pygame.display.update()
                    
                    # Check for home button click
                    if home_rect.collidepoint(event.pos):
                        mode = None
                        difficulty = None
                        break
                    
                    # Check for restart button click
                    if restart_rect.collidepoint(event.pos):
                        board = create_board()
                        game_over = False
                        turn = 1
                        status = "Player 1's Turn"
                        hover_col = None
                        win_positions = []
                        show_restart_dialog = False
                        screen.fill(BLACK)  # Clear screen
                        home_rect, restart_rect = draw_board(board, status, scores)
                        pygame.display.update()

            if mode == "vs_ai" and turn == 2 and not game_over:
                state = board_to_state(board)
                col = agent.get_action(board, opponent=1)
                if is_valid_location(board, col):
                    row = get_next_open_row(board, col)
                    drop_piece(board, row, col, 2)
                    drop_sound.play()  # Play drop sound
                    agent.update_q_table(state, col, -0.01, board_to_state(board))
                    win_positions = winning_move(board, 2)
                    if win_positions:
                        status = "AI Wins!"
                        scores["player2"] += 1
                        game_over = True
                        show_restart_dialog = True
                        win_sound.play()  # Play win sound
                    elif np.all(board != 0):
                        status = "Draw!"
                        scores["draws"] += 1
                        game_over = True
                        show_restart_dialog = True
                        draw_sound.play()  # Play draw sound
                    else:
                        turn = 1
                        status = "Player 1's Turn"
                    screen.fill(BLACK)  # Clear screen
                    home_rect, restart_rect = draw_board(board, status, scores, hover_col, win_positions)
                    pygame.display.update()
                time.sleep(0.5)

            if game_over and not show_restart_dialog:
                home_rect, restart_rect = draw_restart_button()
            if show_restart_dialog:
                yes_rect, no_rect = draw_restart_dialog()
            
            if mode is None:  # Break inner loop if returning to mode selection
                break

if __name__ == "__main__":
    main()