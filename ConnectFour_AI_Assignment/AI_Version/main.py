
import tkinter as tk
import math
import random
import subprocess



# GAME SETTINGS


ROWS = 6
COLS = 7

WINDOW_DEPTH = 2

HUMAN = 1
AI = 2
EMPTY = 0

WINDOW_DEPTH = 4

BLUE = "#1769AA"
DARK_BLUE = "#104B80"
WHITE = "#FFFFFF"
RED = "#F44336"
YELLOW = "#FFD600"
BG_COLOR = "#17212B"



# MAIN WINDOW


root = tk.Tk()

root.title("Connect Four AI Game")
root.geometry("1100x850")
root.minsize(700, 600)
root.configure(bg=BG_COLOR)


# SOUND FUNCTION


# Guti board-e porle Mac-er system sound bajbe
def play_drop_sound():

    try:
        subprocess.Popen(
            ["afplay", "/System/Library/Sounds/Pop.aiff"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

    except Exception:
        root.bell()



# GAME VARIABLES


board = create_board() if False else []

game_over = False
animating = False

winner = EMPTY
winning_cells = []

win_animation_step = 0
win_animation_text = ""

# Prottek notun game-er jonno animation ID
animation_id = 0


# BOARD FUNCTIONS

# Notun empty board create korbe
def create_board():

    return [
        [EMPTY for _ in range(COLS)]
        for _ in range(ROWS)
    ]


# Column-e guti rakhar jayga ache kina check korbe
def is_valid_location(board, col):

    return board[0][col] == EMPTY


# Column-er sobcheye nicher khali row ber korbe
def get_next_open_row(board, col):

    for row in range(ROWS - 1, -1, -1):

        if board[row][col] == EMPTY:
            return row

    return None


# Board-e guti bosabe
def drop_piece(board, row, col, piece):

    board[row][col] = piece


# Board full hoyeche kina check korbe
def is_board_full(board):

    for col in range(COLS):

        if board[0][col] == EMPTY:
            return False

    return True


# WINNING CHECK

# 4 ta guti ek line-e ache kina check korbe
def get_winning_cells(board, piece):

    # Horizontal check
    for row in range(ROWS):

        for col in range(COLS - 3):

            if all(
                board[row][col + i] == piece
                for i in range(4)
            ):

                return [
                    (row, col + i)
                    for i in range(4)
                ]

    # Vertical check
    for row in range(ROWS - 3):

        for col in range(COLS):

            if all(
                board[row + i][col] == piece
                for i in range(4)
            ):

                return [
                    (row + i, col)
                    for i in range(4)
                ]

    # Positive diagonal check
    for row in range(ROWS - 3):

        for col in range(COLS - 3):

            if all(
                board[row + i][col + i] == piece
                for i in range(4)
            ):

                return [
                    (row + i, col + i)
                    for i in range(4)
                ]

    # Negative diagonal check
    for row in range(3, ROWS):

        for col in range(COLS - 3):

            if all(
                board[row - i][col + i] == piece
                for i in range(4)
            ):

                return [
                    (row - i, col + i)
                    for i in range(4)
                ]

    return []


# Winning ache kina check korbe
def winning_move(board, piece):

    return len(get_winning_cells(board, piece)) > 0


# AI HEURISTIC FUNCTION


# 4 ta cell-er combination evaluate korbe
CURRENT_HEURISTIC = 1
# 4 ta alada heuristic diye 4 cell-er combination evaluate korbe
def evaluate_window(window, piece, heuristic=None):

    if heuristic is None:
        heuristic = CURRENT_HEURISTIC

    score = 0
    opponent = HUMAN if piece == AI else AI

    own = window.count(piece)
    empty = window.count(EMPTY)
    enemy = window.count(opponent)

    # Heuristic 1: Basic scoring
    if heuristic == 1:

        if own == 4:
            score += 100
        elif own == 3 and empty == 1:
            score += 10
        elif own == 2 and empty == 2:
            score += 4

        if enemy == 3 and empty == 1:
            score -= 12

    # Heuristic 2: Offensive strategy
    elif heuristic == 2:

        if own == 4:
            score += 100
        elif own == 3 and empty == 1:
            score += 30
        elif own == 2 and empty == 2:
            score += 10

        if enemy == 3 and empty == 1:
            score -= 5

    # Heuristic 3: Defensive strategy
    elif heuristic == 3:

        if own == 4:
            score += 100
        elif own == 3 and empty == 1:
            score += 10
        elif own == 2 and empty == 2:
            score += 3

        if enemy == 3 and empty == 1:
            score -= 40
        elif enemy == 2 and empty == 2:
            score -= 8

    # Heuristic 4: Balanced strategy
    elif heuristic == 4:

        if own == 4:
            score += 100
        elif own == 3 and empty == 1:
            score += 25
        elif own == 2 and empty == 2:
            score += 6

        if enemy == 3 and empty == 1:
            score -= 30
        elif enemy == 2 and empty == 2:
            score -= 5

    return score


# AI board-er position evaluate korbe
def score_position(board, piece, heuristic=None):

    score = 0
    if heuristic is None:
        heuristic = CURRENT_HEURISTIC

    # Center column-e guti rakha beshi valo
    center_array = [
        board[row][COLS // 2]
        for row in range(ROWS)
    ]

    center_count = center_array.count(piece)

    score += center_count * 6

       # Horizontal score
    for row in range(ROWS):
        for col in range(COLS - 3):
            window = board[row][col:col + 4]
            score += evaluate_window(window, piece, heuristic)

    # Vertical score
    for col in range(COLS):
        for row in range(ROWS - 3):
            window = [
                board[row + i][col]
                for i in range(4)
            ]
            score += evaluate_window(window, piece, heuristic)
    # Positive diagonal score
    for row in range(ROWS - 3):

        for col in range(COLS - 3):

            window = [
                board[row + i][col + i]
                for i in range(4)
            ]

            score += evaluate_window(window, piece, heuristic)

    # Negative diagonal score
    for row in range(3, ROWS):

        for col in range(COLS - 3):

            window = [
                board[row - i][col + i]
                for i in range(4)
            ]

            score += evaluate_window(window, piece, heuristic)

    return score


# MINIMAX AI ALGORITHM

# Je column-gulote guti rakha jay segulo ber korbe
def get_valid_locations(board):

    return [
        col for col in range(COLS)
        if is_valid_location(board, col)
    ]


# Game sesh kina check korbe
def is_terminal_node(board):

    return (
        winning_move(board, HUMAN)
        or winning_move(board, AI)
        or len(get_valid_locations(board)) == 0
    )


# Minimax with Alpha-Beta Pruning
def minimax(board, depth, alpha, beta, maximizing_player, heuristic=None):

    valid_locations = get_valid_locations(board)
    if heuristic is None:
        heuristic = CURRENT_HEURISTIC

    terminal = is_terminal_node(board)

    if depth == 0 or terminal:

        if terminal:

            if winning_move(board, AI):

                return None, 100000000

            elif winning_move(board, HUMAN):

                return None, -100000000

            else:

                return None, 0

        else:

            return None, score_position(board, AI, heuristic)

    if maximizing_player:

        value = -math.inf

        best_col = random.choice(valid_locations)

        for col in valid_locations:

            row = get_next_open_row(board, col)

            temp_board = [r[:] for r in board]

            drop_piece(temp_board, row, col, AI)

            new_score = minimax(
                temp_board,
                depth - 1,
                alpha,
                beta,
                False,
                heuristic
            )[1]

            if new_score > value:

                value = new_score
                best_col = col

            alpha = max(alpha, value)

            if alpha >= beta:
                break

        return best_col, value

    else:

        value = math.inf

        best_col = random.choice(valid_locations)

        for col in valid_locations:

            row = get_next_open_row(board, col)

            temp_board = [r[:] for r in board]

            drop_piece(temp_board, row, col, HUMAN)

            new_score = minimax(
                temp_board,
                depth - 1,
                alpha,
                beta,
                True,
                heuristic
            )[1]

            if new_score < value:

                value = new_score
                best_col = col

            beta = min(beta, value)

            if alpha >= beta:
                break

        return best_col, value


# UI DESIGN


top_frame = tk.Frame(
    root,
    bg=BG_COLOR
)

top_frame.pack(
    fill="x",
    pady=12
)


title_label = tk.Label(
    top_frame,
    text="CONNECT FOUR",
    font=("Arial", 28, "bold"),
    bg=BG_COLOR,
    fg=WHITE
)

title_label.pack()


status_label = tk.Label(
    top_frame,
    text="Your Turn - Red",
    font=("Arial", 16, "bold"),
    bg=BG_COLOR,
    fg=RED
)

status_label.pack(pady=5)

# AI Difficulty Selection aikhakhane amra game mode kaj korchi

difficulty_label = tk.Label(
    top_frame,
    text="Select AI Difficulty",
    font=("Arial", 12, "bold"),
    bg=BG_COLOR,
    fg=WHITE
)

difficulty_label.pack(pady=5)

difficulty_var = tk.StringVar(value="Medium")

def change_difficulty(value):

    global WINDOW_DEPTH

    if value == "Easy":
        WINDOW_DEPTH = 1

    elif value == "Medium":
        WINDOW_DEPTH = 2

    elif value == "Hard":
        WINDOW_DEPTH = 4

    status_label.config(
        text=f"AI Difficulty: {value}"
    )

difficulty_menu = tk.OptionMenu(
    top_frame,
    difficulty_var,
    "Easy",
    "Medium",
    "Hard",
    command=change_difficulty
)

difficulty_menu.pack(pady=5)

# Heuristic select korar option
heuristic_label = tk.Label(
    top_frame,
    text="Select AI Heuristic (1-4)",
    font=("Arial", 12, "bold"),
    bg=BG_COLOR,
    fg=WHITE
)

heuristic_label.pack(pady=5)

heuristic_var = tk.IntVar(value=1)

def change_heuristic():
    global CURRENT_HEURISTIC
    CURRENT_HEURISTIC = heuristic_var.get()
    status_label.config(
        text=f"Heuristic {CURRENT_HEURISTIC} Selected"
    )

heuristic_options = {
    1: "1 - Basic",
    2: "2 - Offensive",
    3: "3 - Defensive",
    4: "4 - Balanced"
}

heuristic_var = tk.StringVar(value="1 - Basic")

def change_heuristic(value):
    global CURRENT_HEURISTIC

    CURRENT_HEURISTIC = int(value.split(" - ")[0])

    status_label.config(
        text=f"Heuristic {CURRENT_HEURISTIC} Selected"
    )

heuristic_menu = tk.OptionMenu(
    top_frame,
    heuristic_var,
    *heuristic_options.values(),
    command=change_heuristic
)

heuristic_menu.pack(pady=5)



# NEW GAME BUTTON

button_frame = tk.Frame(
    root,
    bg=BG_COLOR
)

button_frame.pack(pady=8)


new_game_button = tk.Label(
    button_frame,
    text="  NEW GAME  ",
    font=("Arial", 14, "bold"),
    bg="#00C853",
    fg=WHITE,
    padx=15,
    pady=10,
    cursor="hand2"
)

new_game_button.pack()


# Button-e mouse nile color change hobe
def button_enter(event):

    new_game_button.config(
        bg="#00A844"
    )


def button_leave(event):

    new_game_button.config(
        bg="#00C853"
    )


new_game_button.bind("<Enter>", button_enter)
new_game_button.bind("<Leave>", button_leave)

new_game_button.bind(
    "<Button-1>",
    lambda event: new_game()
)


# GAME BOARD CANVAS

board_frame = tk.Frame(
    root,
    bg=BG_COLOR
)

board_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=15
)


canvas = tk.Canvas(
    board_frame,
    bg=BG_COLOR,
    highlightthickness=0
)

canvas.pack(
    fill="both",
    expand=True
)


# BOARD SIZE CALCULATION


# Window size onujayi board-er size calculate korbe
def get_board_layout():

    width = max(canvas.winfo_width(), 100)
    height = max(canvas.winfo_height(), 100)

    # Board-er cell size screen-er available space onujayi hobe
    cell = min(
        width / COLS,
        height / ROWS
    )

    board_width = cell * COLS
    board_height = cell * ROWS

    x_offset = (width - board_width) / 2
    y_offset = (height - board_height) / 2

    return cell, x_offset, y_offset


# DRAW BOARD


# Board, hole ebong guti draw korbe
def draw_board():

    canvas.delete("all")

    cell, x_offset, y_offset = get_board_layout()

    board_width = cell * COLS
    board_height = cell * ROWS

    # Blue board draw
    canvas.create_rectangle(
        x_offset,
        y_offset,
        x_offset + board_width,
        y_offset + board_height,
        fill=BLUE,
        outline=DARK_BLUE,
        width=5
    )

    # Prottekta hole ebong guti draw
    for row in range(ROWS):

        for col in range(COLS):

            x = x_offset + col * cell + cell / 2
            y = y_offset + row * cell + cell / 2

            radius = cell * 0.40

            color = WHITE

            if board[row][col] == HUMAN:

                color = RED

            elif board[row][col] == AI:

                color = YELLOW

            canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=color,
                outline="#0B3557",
                width=2
            )


# WIN ANIMATION

# Winning coin-gulo highlight korbe
def winning_coin_animation():

    global win_animation_step

    if not game_over:
        return

    draw_board()

    cell, x_offset, y_offset = get_board_layout()

    # Winning guti-gulo blink korbe
    if win_animation_step % 2 == 0:

        for row, col in winning_cells:

            x = x_offset + col * cell + cell / 2
            y = y_offset + row * cell + cell / 2

            radius = cell * 0.43

            canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                outline=WHITE,
                width=6
            )

    # Board-er majkhane winning message
    width = canvas.winfo_width()
    height = canvas.winfo_height()

    center_x = width / 2
    center_y = height / 2

    if win_animation_step % 2 == 0:

        box_color = "#00C853"

    else:

        box_color = "#FF9800"

    canvas.create_rectangle(
        center_x - 190,
        center_y - 55,
        center_x + 190,
        center_y + 55,
        fill="#101820",
        outline=box_color,
        width=5
    )

    canvas.create_text(
        center_x,
        center_y,
        text=win_animation_text,
        font=("Arial", 30, "bold"),
        fill=box_color
    )

    win_animation_step += 1

    root.after(
        300,
        winning_coin_animation
    )


# SHOW WINNER

def show_winner(piece):

    global game_over
    global winner
    global winning_cells
    global win_animation_step
    global win_animation_text

    game_over = True
    winner = piece

    winning_cells = get_winning_cells(board, piece)

    if piece == HUMAN:

        win_animation_text = "YOU WIN!"

        status_label.config(
            text="Congratulations! You Won!",
            fg=RED
        )

    else:

        win_animation_text = "AI WINS!"

        status_label.config(
            text="AI Won! Try Again!",
            fg=YELLOW
        )

    win_animation_step = 0

    winning_coin_animation()



# DRAW TIE MESSAGE


def show_draw():

    global game_over

    game_over = True

    status_label.config(
        text="Game Draw!",
        fg=WHITE
    )

    draw_board()

    width = canvas.winfo_width()
    height = canvas.winfo_height()

    canvas.create_text(
        width / 2,
        height / 2,
        text="GAME DRAW!",
        font=("Arial", 32, "bold"),
        fill=WHITE
    )


# COIN DROP ANIMATION

# Guti upore theke niche nambe
def animate_drop(row, col, piece, callback=None):

    global animating
    global animation_id

    this_animation = animation_id

    # Animation-er current position
    progress = 0.0

    def move_coin():

        global animating

        nonlocal progress

        # Notun game start hole purono animation bondho hobe
        if this_animation != animation_id:
            return

        # Protibar current window size abar calculate korbe
        cell, x_offset, y_offset = get_board_layout()

        center_x = x_offset + col * cell + cell / 2

        target_y = y_offset + row * cell + cell / 2

        start_y = y_offset - cell / 2

        current_y = start_y + (target_y - start_y) * progress

        radius = cell * 0.40

        color = RED if piece == HUMAN else YELLOW

        # Prothom bar coin create korbe
        if progress == 0:

            falling_coin = canvas.create_oval(
                center_x - radius,
                current_y - radius,
                center_x + radius,
                current_y + radius,
                fill=color,
                outline="#0B3557",
                width=2,
                tags="falling_coin"
            )

        else:

            items = canvas.find_withtag("falling_coin")

            if items:

                falling_coin = items[-1]

                canvas.coords(
                    falling_coin,
                    center_x - radius,
                    current_y - radius,
                    center_x + radius,
                    current_y + radius
                )

        if progress < 1:

            progress = min(progress + 0.020, 1)

            root.after(16, move_coin)

        else:

            canvas.delete("falling_coin")

            drop_piece(
                board,
                row,
                col,
                piece
            )

            play_drop_sound()

            # Animation sesh hole lock khule dibe
            animating = False

            draw_board()

            if callback:
                callback()

    move_coin()



# HUMAN MOVE


# Human mouse diye column select korbe
def human_move(event):

    global animating

    if game_over or animating:
        return

    cell, x_offset, y_offset = get_board_layout()

    col = int(
        (event.x - x_offset) // cell
    )

    if col < 0 or col >= COLS:
        return

    if not is_valid_location(board, col):
        return

    row = get_next_open_row(board, col)

    if row is None:
        return

    animating = True

    status_label.config(
        text="Your coin is falling...",
        fg=RED
    )

    animate_drop(
        row,
        col,
        HUMAN,
        human_move_finished
    )


# Human move sesh hole ki hobe
def human_move_finished():

    if game_over:
        return

    if winning_move(board, HUMAN):

        show_winner(HUMAN)
        return

    if is_board_full(board):

        show_draw()
        return

    status_label.config(
        text="AI Thinking...",
        fg=YELLOW
    )

    root.after(
        350,
        ai_move
    )



# AI MOVE


# AI Minimax use kore best move select korbe
def ai_move():

    global animating

    if game_over or animating:
        return

    valid_locations = get_valid_locations(board)

    if not valid_locations:

        show_draw()
        return

    col, minimax_score = minimax(
        board,
        WINDOW_DEPTH,
        -math.inf,
        math.inf,
        True,
        CURRENT_HEURISTIC
    )

    if col is None:

        col = random.choice(valid_locations)

    row = get_next_open_row(board, col)

    if row is None:
        return

    animating = True

    status_label.config(
        text="AI Playing...",
        fg=YELLOW
    )

    animate_drop(
        row,
        col,
        AI,
        ai_move_finished
    )


# AI move sesh hole ki hobe
def ai_move_finished():

    if game_over:
        return

    if winning_move(board, AI):

        show_winner(AI)
        return

    if is_board_full(board):

        show_draw()
        return

    status_label.config(
        text="Your Turn - Red",
        fg=RED
    )



# NEW GAME FUNCTION


# New Game click korle sob reset hobe
def new_game():

    global board
    global game_over
    global animating
    global winner
    global winning_cells
    global win_animation_step
    global win_animation_text
    global animation_id

    # Purono animation bondho korbe
    animation_id += 1

    board = create_board()

    game_over = False
    animating = False

    winner = EMPTY
    winning_cells = []

    win_animation_step = 0
    win_animation_text = ""

    status_label.config(
        text="Your Turn - Red",
        fg=RED
    )

    draw_board()



# MOUSE CLICK EVENT


# Board-e click korle human move hobe
canvas.bind(
    "<Button-1>",
    human_move
)


# WINDOW RESIZE EVENT

# Window choto-boro korle board abar draw hobe
def on_canvas_resize(event):

    # Animation cholakalin board delete korbe na
    if not animating:

        draw_board()

        # Game sesh hole winning message abar show korbe
        if game_over:

            root.after(
                50,
                winning_coin_animation
            )


canvas.bind(
    "<Configure>",
    on_canvas_resize
)

# START GAME

# Prothome empty board create hobe
board = create_board()

# Board show korbe
root.after(
    100,
    draw_board
)

# Game window open thakbe
root.mainloop()

