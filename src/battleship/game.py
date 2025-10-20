from __future__ import annotations
from typing import Tuple
from .board import Board

ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def print_board(board: Board) -> None:
    header = "   " + " ".join([f"{i:>2}" for i in range(1, board.size + 1)])
    print(header)
    for r, line in enumerate(board.render_public()):
        print(f"{ABC[r]}  {line}")

def play(seed: int | None = None) -> None:
    """
    Run one game loop until all ships are sunk or user quits.
    """
    board = Board(size=10, seed=seed)
    turns = 0
    hits = 0
    total_ship_cells = sum(len(cells) for cells in board._ships.values())

    print("\n=== BATTLESHIP ===")
    print("Enter coordinates like A5, J10, etc. (A-J rows, 1-10 columns).")
    print("Type 'q' to quit.\n")

    while not board.all_sunk():
        print_board(board)
        raw = input("\nYour shot: ").strip()
        if raw.lower() in {"q", "quit", "exit"}:
            print("Goodbye!")
            return

        coord = Board.coord_from_text(raw)
        if coord is None:
            print("Invalid format. Use A1..J10.")
            continue

        result = board.fire(coord)
        turns += 1

        if result == "invalid":
            print("That spot is off the board. Try again.")
        elif result == "repeat":
            print("You've already fired there.")
        elif result == "miss":
            print("Miss.")
        elif result == "hit":
            hits += 1
            print("Hit!")
        elif result == "sunk":
            hits += 1
            ship = board._coord_to_ship[coord]
            print(f"Hit and sunk the {ship}!")
        else:
            print("Unknown result — try again.")

    print_board(board)
    print(f"\nAll enemy ships destroyed in {turns} shots ({hits} hits, {turns - hits} misses).")
    print("Victory!")
