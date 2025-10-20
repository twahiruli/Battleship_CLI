from src.battleship.board import Board

def test_parse_coords_and_fire_cycle():
    b = Board(size=5, seed=42)  # small board for quick test
    # basic parsing
    assert Board.coord_from_text("A1") == (0, 0)
    assert Board.coord_from_text("C3") == (2, 2)
    assert Board.coord_from_text("Z9") is not None  # letter is parsed; bounds checked on fire

    # fire out of bounds
    assert b.fire((-1, 0)) == "invalid"
    assert b.fire((0, 5)) == "invalid"

    # first shot at A1 is either hit or miss; shooting again is repeat
    first = b.fire((0, 0))
    assert first in {"hit", "miss", "sunk"}
    assert b.fire((0, 0)) == "repeat"
