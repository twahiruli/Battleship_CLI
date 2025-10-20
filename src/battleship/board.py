from __future__ import annotations
from dataclasses import dataclass
from typing import List, Set, Tuple, Dict
import random

Coord = Tuple[int, int]  # (row, col) zero-based


@dataclass(frozen=True)
class ShipSpec:
    name: str
    length: int


DEFAULT_FLEET: List[ShipSpec] = [
    ShipSpec("Carrier", 5),
    ShipSpec("Battleship", 4),
    ShipSpec("Cruiser", 3),
    ShipSpec("Submarine", 3),
    ShipSpec("Destroyer", 2),
]


class Board:
    

    def __init__(self, size: int = 10, fleet: List[ShipSpec] | None = None, seed: int | None = None) -> None:
        self.size = size
        self.fleet = fleet or DEFAULT_FLEET
        self.rng = random.Random(seed)

        # Grid state
        self.misses: Set[Coord] = set()
        self.hits: Set[Coord] = set()

        # Ships: name -> set of coordinates; and a reverse lookup coord -> name
        self._ships: Dict[str, Set[Coord]] = {}
        self._coord_to_ship: Dict[Coord, str] = {}

        self._place_all_ships()

    # --------- placement ---------

    def _place_all_ships(self) -> None:
        for spec in self.fleet:
            placed = False
            attempts = 0
            while not placed:
                attempts += 1
                if attempts > 10_000:
                    raise RuntimeError("Could not place fleet (too crowded). Try a different seed.")
                orientation = self.rng.choice(["H", "V"])
                r = self.rng.randrange(self.size)
                c = self.rng.randrange(self.size)
                if self._can_place(spec.length, (r, c), orientation):
                    coords = self._generate_coords((r, c), spec.length, orientation)
                    self._ships[spec.name] = set(coords)
                    for coord in coords:
                        self._coord_to_ship[coord] = spec.name
                    placed = True

    def _in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.size and 0 <= c < self.size

    def _generate_coords(self, start: Coord, length: int, orientation: str) -> List[Coord]:
        r, c = start
        if orientation == "H":
            return [(r, c + i) for i in range(length)]
        else:
            return [(r + i, c) for i in range(length)]

    def _can_place(self, length: int, start: Coord, orientation: str) -> bool:
        coords = self._generate_coords(start, length, orientation)
        # All in bounds?
        if not all(self._in_bounds(r, c) for (r, c) in coords):
            return False
        # No overlap?
        for coord in coords:
            if coord in self._coord_to_ship:
                return False
        return True  # (We allow touching for simplicity.)

    # --------- gameplay ---------

    def all_sunk(self) -> bool:
        return all(self._is_ship_sunk(name) for name in self._ships)

    def _is_ship_sunk(self, name: str) -> bool:
        return self._ships[name].issubset(self.hits)

    def fire(self, coord: Coord) -> str:
        """
        Player fires at coord.
        Returns one of: "invalid", "repeat", "miss", "hit", "sunk"
        """
        r, c = coord
        if not self._in_bounds(r, c):
            return "invalid"
        if coord in self.hits or coord in self.misses:
            return "repeat"

        if coord in self._coord_to_ship:
            self.hits.add(coord)
            ship_name = self._coord_to_ship[coord]
            if self._is_ship_sunk(ship_name):
                return "sunk"
            return "hit"
        else:
            self.misses.add(coord)
            return "miss"

    # --------- rendering ---------

    def render_public(self) -> List[str]:
        """
        Returns a list of strings representing the player-visible board.
        Ships are hidden; only hits/misses shown.
        '·' unknown, 'O' miss, 'X' hit.
        """
        rows = []
        for r in range(self.size):
            row_chars = []
            for c in range(self.size):
                coord = (r, c)
                if coord in self.hits:
                    row_chars.append("X")
                elif coord in self.misses:
                    row_chars.append("O")
                else:
                    row_chars.append("·")
            rows.append(" ".join(row_chars))
        return rows

    @staticmethod
    def coord_from_text(text: str) -> Coord | None:
        """
        Parse 'A1' .. 'J10' into zero-based (row, col).
        Returns None if invalid format.
        """
        text = text.strip().upper()
        if text == "":
            return None
        if text[0] < "A" or text[0] > "Z":
            return None
        row = ord(text[0]) - ord("A")
        num = text[1:].strip()
        if not num.isdigit():
            return None
        col = int(num) - 1
        return (row, col)
