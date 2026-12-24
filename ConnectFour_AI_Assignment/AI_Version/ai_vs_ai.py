import math
import random
import csv

ROWS = 6
COLS = 7

EMPTY = 0
PLAYER1 = 1
PLAYER2 = 2

WINDOW_DEPTH = 4

CURRENT_HEURISTIC = 1
# Empty board create korbe
def create_board():
    return [
        [EMPTY for _ in range(COLS)]
        for _ in range(ROWS)
    ]


# Column-e guti rakhar jayga ache kina check korbe
def is_valid_location(board, col):
    return board[0][col] == EMPTY


# Column-er nicher khali row ber korbe
def get_next_open_row(board, col):
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            return row
    return None


# Board-e guti bosabe
def drop_piece(board, row, col, piece):
    board[row][col] = piece


# Valid column ber korbe
def get_valid_locations(board):
    return [
        col for col in range(COLS)
        if is_valid_location(board, col)
    ]
# 4 ta guti ek line-e ache kina check korbe
def winning_move(board, piece):

    # Horizontal check
    for row in range(ROWS):
        for col in range(COLS - 3):
            if all(board[row][col + i] == piece for i in range(4)):
                return True

    # Vertical check
    for row in range(ROWS - 3):
        for col in range(COLS):
            if all(board[row + i][col] == piece for i in range(4)):
                return True

    # Positive diagonal check
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if all(board[row + i][col + i] == piece for i in range(4)):
                return True

    # Negative diagonal check
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if all(board[row - i][col + i] == piece for i in range(4)):
                return True

    return False


# Game sesh kina check korbe
def is_terminal_node(board):
    return (
        winning_move(board, PLAYER1)
        or winning_move(board, PLAYER2)
        or len(get_valid_locations(board)) == 0
    )
# 4 ta cell evaluate korbe
def evaluate_window(window, piece, heuristic):

    score = 0
    opponent = PLAYER1 if piece == PLAYER2 else PLAYER2

    own = window.count(piece)
    empty = window.count(EMPTY)
    enemy = window.count(opponent)

    # Heuristic 1: Basic
    if heuristic == 1:
        if own == 4:
            score += 100
        elif own == 3 and empty == 1:
            score += 10
        elif own == 2 and empty == 2:
            score += 4

        if enemy == 3 and empty == 1:
            score -= 12

    # Heuristic 2: Offensive
    elif heuristic == 2:
        if own == 4:
            score += 100
        elif own == 3 and empty == 1:
            score += 30
        elif own == 2 and empty == 2:
            score += 10

        if enemy == 3 and empty == 1:
            score -= 5

    # Heuristic 3: Defensive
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

    # Heuristic 4: Balanced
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
# Board-er sob position evaluate korbe
def score_position(board, piece, heuristic):

    score = 0

    # Center column score
    center_array = [
        board[row][COLS // 2]
        for row in range(ROWS)
    ]

    score += center_array.count(piece) * 6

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
# Minimax algorithm with Alpha-Beta Pruning
def minimax(board, depth, alpha, beta, maximizing_player, heuristic):

    valid_locations = get_valid_locations(board)
    terminal = is_terminal_node(board)

    if depth == 0 or terminal:

        if terminal:
            if winning_move(board, PLAYER1):
                return None, 100000000
            elif winning_move(board, PLAYER2):
                return None, -100000000
            else:
                return None, 0

        return None, score_position(board, PLAYER1, heuristic)

    if maximizing_player:

        value = -math.inf
        best_col = random.choice(valid_locations)

        for col in valid_locations:

            row = get_next_open_row(board, col)
            temp_board = [r[:] for r in board]

            drop_piece(temp_board, row, col, PLAYER1)

            new_score = minimax(
                temp_board, depth - 1,
                alpha, beta, False, heuristic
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

            drop_piece(temp_board, row, col, PLAYER2)

            new_score = minimax(
                temp_board, depth - 1,
                alpha, beta, True, heuristic
            )[1]

            if new_score < value:
                value = new_score
                best_col = col

            beta = min(beta, value)

            if alpha >= beta:
                break

        return best_col, value
    # Duita AI-er moddhe ekta game chalabe
def play_game(heuristic, first_player):

    board = create_board()
    current_player = first_player

    while True:

        col, score = minimax(
            board,
            WINDOW_DEPTH,
            -math.inf,
            math.inf,
            current_player == PLAYER1,
            heuristic
        )

        if col is None:
            return 0

        row = get_next_open_row(board, col)
        drop_piece(board, row, col, current_player)

        if winning_move(board, current_player):
            return current_player

        if not get_valid_locations(board):
            return 0

        # Next player-er turn
        if current_player == PLAYER1:
            current_player = PLAYER2
        else:
            current_player = PLAYER1
            # Prottek heuristic diye 100 ta game run korbe
def run_simulation():

    results = []

    for heuristic in range(1, 5):

        player1_wins = 0
        player2_wins = 0
        draws = 0

        print(f"\nHeuristic {heuristic} Simulation Started")

        for game in range(100):

            # First player alternate korbe
            if game % 2 == 0:
                first_player = PLAYER1
            else:
                first_player = PLAYER2

            winner = play_game(heuristic, first_player)

            if winner == PLAYER1:
                player1_wins += 1
            elif winner == PLAYER2:
                player2_wins += 1
            else:
                draws += 1

        results.append([
            heuristic,
            100,
            player1_wins,
            player2_wins,
            draws
        ])

        print("Player 1 Wins:", player1_wins)
        print("Player 2 Wins:", player2_wins)
        print("Draws:", draws)

    return results

# Simulation result CSV file-e save korbe
def save_results(results):

    with open("results/results.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Heuristic",
            "Games",
            "AI1_Wins",
            "AI2_Wins",
            "Draws",
            "Win_Loss_Ratio"
        ])

        for result in results:

            heuristic, games, ai1, ai2, draws = result

            total_wins = ai1 + ai2

            if total_wins == 0:
                ratio = "0:0"
            else:
                from math import gcd
                common = gcd(ai1, ai2)
                ratio = f"{ai1 // common}:{ai2 // common}"

            writer.writerow([
                heuristic,
                games,
                ai1,
                ai2,
                draws,
                ratio
            ])

    print("\nResults saved in results/results.csv")


# Program start
if __name__ == "__main__":

    results = run_simulation()
    save_results(results)
