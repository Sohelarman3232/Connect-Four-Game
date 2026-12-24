
import tkinter as tk
import subprocess

# GAME SETTINGS

ROWS = 6
COLS = 7

PLAYER1 = 1
PLAYER2 = 2
EMPTY = 0

BLUE = "#1769AA"
DARK_BLUE = "#104B80"
WHITE = "#FFFFFF"
RED = "#F44336"
YELLOW = "#FFD600"
BG_COLOR = "#17212B"



# MAIN WINDOW

root = tk.Tk()

root.title("Connect Four - Two Players")
root.geometry("1100x850")
root.minsize(700, 600)
root.configure(bg=BG_COLOR)


# F11 diye full screen on/off hobe
def toggle_fullscreen(event=None):
    root.attributes(
        "-fullscreen",
        not root.attributes("-fullscreen")
    )


# Escape diye full screen theke ber hobe
def exit_fullscreen(event=None):
    root.attributes("-fullscreen", False)


root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", exit_fullscreen)



# SOUND FUNCTION


# Guti board-e porle sound bajbe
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


board = []

current_player = PLAYER1

game_over = False
animating = False

winner = EMPTY
winning_cells = []

win_animation_step = 0
win_animation_text = ""

animation_id = 0



# BOARD FUNCTIONS


# Notun empty board create korbe
def create_board():
    return [
        [EMPTY for _ in range(COLS)]
        for _ in range(ROWS)
    ]


# Column-e jayga ache kina check korbe
def is_valid_location(board, col):
    return board[0][col] == EMPTY


# Nicher diker khali row ber korbe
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


# Keu win koreche kina check korbe
def winning_move(board, piece):
    return len(get_winning_cells(board, piece)) > 0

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
    text="Player 1 Turn - Red",
    font=("Arial", 16, "bold"),
    bg=BG_COLOR,
    fg=RED
)

status_label.pack(pady=5)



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


# Mouse nile button-er color change hobe
def button_enter(event):
    new_game_button.config(bg="#00A844")


def button_leave(event):
    new_game_button.config(bg="#00C853")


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


# Blue board, white hole ebong guti draw korbe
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

            if board[row][col] == PLAYER1:
                color = RED

            elif board[row][col] == PLAYER2:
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


# Winning guti-gulo blink korbe
def winning_coin_animation():

    global win_animation_step

    if not game_over:
        return

    draw_board()

    cell, x_offset, y_offset = get_board_layout()

    # Winning guti highlight korbe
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

    # Winning message-er position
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

    if piece == PLAYER1:

        win_animation_text = "PLAYER 1 WINS!"

        status_label.config(
            text="Player 1 (RED) Wins!",
            fg=RED
        )

    else:

        win_animation_text = "PLAYER 2 WINS!"

        status_label.config(
            text="Player 2 (YELLOW) Wins!",
            fg=YELLOW
        )

    win_animation_step = 0

    winning_coin_animation()


# DRAW MESSAGE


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

    progress = 0.0

    def move_coin():

        global animating

        nonlocal progress

        # Notun game start hole purono animation bondho hobe
        if this_animation != animation_id:
            return

        cell, x_offset, y_offset = get_board_layout()

        center_x = x_offset + col * cell + cell / 2

        target_y = y_offset + row * cell + cell / 2

        start_y = y_offset - cell / 2

        current_y = start_y + (target_y - start_y) * progress

        radius = cell * 0.40

        color = RED if piece == PLAYER1 else YELLOW

        # Prothom bar coin create korbe
        if progress == 0:

            canvas.create_oval(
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

            root.after(20, move_coin)

        else:

            canvas.delete("falling_coin")

            drop_piece(
                board,
                row,
                col,
                piece
            )

            play_drop_sound()

            animating = False

            draw_board()

            if callback:
                callback()

    move_coin()


# PLAYER MOVE


# Mouse diye column select korbe
def player_move(event):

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

    player = current_player

    animating = True

    if player == PLAYER1:

        status_label.config(
            text="Player 1 coin is falling...",
            fg=RED
        )

    else:

        status_label.config(
            text="Player 2 coin is falling...",
            fg=YELLOW
        )

    animate_drop(
        row,
        col,
        player,
        lambda: player_move_finished(player)
    )


# Ekjon player-er move sesh hole next player-er turn hobe
def player_move_finished(player):

    global current_player
    global game_over

    if game_over:
        return

    # Current player win koreche kina check
    if winning_move(board, player):

        show_winner(player)
        return

    # Board full hole draw
    if is_board_full(board):

        show_draw()
        return

    # Player change korbe
    if player == PLAYER1:

        current_player = PLAYER2

        status_label.config(
            text="Player 2 Turn - Yellow",
            fg=YELLOW
        )

    else:

        current_player = PLAYER1

        status_label.config(
            text="Player 1 Turn - Red",
            fg=RED
        )


# NEW GAME FUNCTION

# New Game click korle sob reset hobe
def new_game():

    global board
    global current_player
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

    current_player = PLAYER1

    game_over = False
    animating = False

    winner = EMPTY
    winning_cells = []

    win_animation_step = 0
    win_animation_text = ""

    status_label.config(
        text="Player 1 Turn - Red",
        fg=RED
    )

    draw_board()



# MOUSE CLICK EVENT

# Board-e click korle player move hobe
canvas.bind(
    "<Button-1>",
    player_move
)


# WINDOW RESIZE EVENT

# Window choto-boro korle board abar draw hobe
def on_canvas_resize(event):

    if not animating:

        draw_board()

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


board = create_board()

root.after(
    100,
    draw_board
)

root.mainloop()

