from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass
from enum import IntFlag
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Set, Tuple

Cell = Tuple[int, int]


class Direction(IntFlag):
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def opposite(self) -> "Direction":
        return _OPPOSITE[self]

    @property
    def step(self) -> Cell:
        return _STEP[self]


_OPPOSITE: Dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST,
}

_STEP: Dict[Direction, Cell] = {
    Direction.NORTH: (-1, 0),
    Direction.EAST: (0, 1),
    Direction.SOUTH: (1, 0),
    Direction.WEST: (0, -1),
}

ALL_WALLS = Direction.NORTH | Direction.EAST | Direction.SOUTH | Direction.WEST
_DIRECTION_ORDER: Tuple[Direction, ...] = (
    Direction.NORTH,
    Direction.EAST,
    Direction.SOUTH,
    Direction.WEST,
)
_PATH_CHARS: Dict[Cell, str] = {
    (-1, 0): "N",
    (1, 0): "S",
    (0, -1): "W",
    (0, 1): "E",
}

_PATTERN: List[str] = [
    "X.X.XXX",
    "X.X...X",
    "XXXXXXX",
    "..XXX..",
    "..XXX..",
]
_PATTERN_HEIGHT = len(_PATTERN)
_PATTERN_WIDTH = len(_PATTERN[0])
_THEME_NAMES = ["ascii", "unicode", "colour"]


def _path_direction(start: Cell, end: Cell) -> str:
    delta = end[0] - start[0], end[1] - start[1]
    return _PATH_CHARS[delta]


@dataclass(frozen=True)
class MazeData:
    width: int
    height: int
    grid: List[List[int]]
    entry: Cell
    exit: Cell
    path: List[Cell]
    seed: int
    perfect: bool
    pattern_cells: Set[Cell]

    def shortest_path_directions(self) -> str:
        return "".join(
            _path_direction(current, next_cell)
            for current, next_cell in zip(self.path, self.path[1:])
        )

    def hex_lines(self) -> List[str]:
        return ["".join(f"{cell:X}" for cell in row) for row in self.grid]

    def footer_lines(self) -> List[str]:
        return [
            f"{self.entry[1]},{self.entry[0]}",
            f"{self.exit[1]},{self.exit[0]}",
            self.shortest_path_directions(),
        ]

    def render_ascii(self, show_path: bool = True, theme: str = "ascii") -> str:
        walls = {
            "corner": "+",
            "hwall": "---",
            "vwall": "|",
            "space": "   ",
            "solid": "###",
        }
        if theme == "unicode":
            walls = {
                "corner": "┼",
                "hwall": "───",
                "vwall": "│",
                "space": "   ",
                "solid": "███",
            }
        use_colour = theme == "colour"

        if theme == "colour":
            walls = {
                "corner": "+",
                "hwall": "---",
                "vwall": "|",
                "space": "   ",
                "solid": "███",
            }

        path_set = set(self.path) if show_path else set()
        lines: List[str] = []
        for row in range(self.height):
            top = walls["corner"]
            middle = walls["vwall"]
            for col in range(self.width):
                value = self.grid[row][col]
                top += walls["hwall"] if value & Direction.NORTH else walls["space"]
                top += walls["corner"]
                if (row, col) in self.pattern_cells:
                    cell_content = walls["solid"]
                elif (row, col) == self.entry:
                    cell_content = " E "
                elif (row, col) == self.exit:
                    cell_content = " X "
                elif (row, col) in path_set:
                    cell_content = " . "
                else:
                    cell_content = "   "
                if value & Direction.EAST:
                    middle += cell_content + walls["vwall"]
                else:
                    middle += cell_content + " "
            lines.append(top)
            lines.append(middle)
        border = walls["corner"] + (walls["hwall"] + walls["corner"]) * self.width
        lines.append(border)

        if use_colour:
            grey = "\x1b[37m"
            cyan = "\x1b[36m"
            green = "\x1b[32m"
            reset = "\x1b[0m"
            coloured_lines = []
            for line in lines:
                coloured_line = line.replace("███", f"{grey}███{reset}")
                coloured_line = coloured_line.replace(" E ", f"{green} E {reset}")
                coloured_line = coloured_line.replace(" X ", f"{cyan} X {reset}")
                coloured_line = coloured_line.replace(" . ", f"{cyan} . {reset}")
                coloured_lines.append(coloured_line)
            lines = coloured_lines

        return "\n".join(lines)


class MazeGenerator:
    """Generate a maze that can be written to the A-Maze-ing output format."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: Cell,
        exit: Cell,
        perfect: bool,
        seed: Optional[int] = None,
        include_pattern: bool = True,
    ) -> None:
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed if seed is not None else random.randrange(2**32)
        self.random = random.Random(self.seed)
        self.include_pattern = include_pattern
        self.pattern_cells: Set[Cell] = set()
        self.grid: List[List[int]] = [
            [int(ALL_WALLS)] * self.width for _ in range(self.height)
        ]

        self._validate_dimensions()
        self._locate_pattern_cells()

    def _validate_dimensions(self) -> None:
        if self.width < 2 or self.height < 2:
            raise ValueError("WIDTH and HEIGHT must both be at least 2.")
        if not self._in_bounds(self.entry):
            raise ValueError("ENTRY is outside the maze bounds.")
        if not self._in_bounds(self.exit):
            raise ValueError("EXIT is outside the maze bounds.")
        if self.entry == self.exit:
            raise ValueError("ENTRY and EXIT must be different cells.")

    def _locate_pattern_cells(self) -> None:
        if not self.include_pattern:
            return
        anchors = [
            (1, 1),
            (1, self.width - _PATTERN_WIDTH - 1),
            (self.height - _PATTERN_HEIGHT - 1, 1),
            (self.height - _PATTERN_HEIGHT - 1, self.width - _PATTERN_WIDTH - 1),
        ]
        for anchor_row, anchor_col in anchors:
            if anchor_row < 0 or anchor_col < 0:
                continue
            candidate = self._pattern_from_anchor(anchor_row, anchor_col)
            if not candidate:
                continue
            if self.entry in candidate or self.exit in candidate:
                continue
            if not self._pattern_preserves_connectivity(candidate):
                continue
            self.pattern_cells = candidate
            return

    def _pattern_preserves_connectivity(self, candidate: Set[Cell]) -> bool:
        if self.entry in candidate or self.exit in candidate:
            return False
        visited: Set[Cell] = {self.entry}
        stack: List[Cell] = [self.entry]
        while stack:
            cell = stack.pop()
            for direction in _DIRECTION_ORDER:
                neighbour = self._neighbour(cell, direction)
                if not self._in_bounds(neighbour):
                    continue
                if neighbour in candidate:
                    continue
                if neighbour in visited:
                    continue
                visited.add(neighbour)
                stack.append(neighbour)
        expected = {
            (row, col)
            for row in range(self.height)
            for col in range(self.width)
            if (row, col) not in candidate
        }
        return visited == expected

    def _pattern_from_anchor(self, anchor_row: int, anchor_col: int) -> Set[Cell]:
        cells: Set[Cell] = set()
        for row_offset, row in enumerate(_PATTERN):
            for col_offset, marker in enumerate(row):
                if marker != "X":
                    continue
                cell = (anchor_row + row_offset, anchor_col + col_offset)
                if not self._in_bounds(cell):
                    return set()
                cells.add(cell)
        return cells

    def _in_bounds(self, cell: Cell) -> bool:
        return 0 <= cell[0] < self.height and 0 <= cell[1] < self.width

    def generate(self) -> MazeData:
        self._carve_perfect_maze()
        if not self.perfect:
            self._add_playable_loops()
        self._seal_pattern_cells()
        path = self._shortest_path()
        if not path:
            raise ValueError("Could not find a valid path from ENTRY to EXIT.")
        return MazeData(
            width=self.width,
            height=self.height,
            grid=self.grid,
            entry=self.entry,
            exit=self.exit,
            path=path,
            seed=self.seed,
            perfect=self.perfect,
            pattern_cells=self.pattern_cells,
        )

    def _carve_perfect_maze(self) -> None:
        start = self.entry
        if start in self.pattern_cells:
            raise ValueError("ENTRY cannot be placed inside the 42 pattern.")
        stack: List[Cell] = [start]
        visited: Set[Cell] = {start}
        while stack:
            cell = stack[-1]
            neighbours = [
                neighbour
                for neighbour in self._valid_neighbours(cell)
                if neighbour not in visited
            ]
            if not neighbours:
                stack.pop()
                continue
            next_cell = self.random.choice(neighbours)
            self._open_wall(cell, next_cell)
            visited.add(next_cell)
            stack.append(next_cell)

        expected_cells = {
            (row, col)
            for row in range(self.height)
            for col in range(self.width)
            if (row, col) not in self.pattern_cells
        }
        if visited != expected_cells:
            raise ValueError("Could not generate a fully connected maze region.")

    def _valid_neighbours(self, cell: Cell) -> Iterator[Cell]:
        for direction in _DIRECTION_ORDER:
            neighbour = self._neighbour(cell, direction)
            if not self._in_bounds(neighbour):
                continue
            if neighbour in self.pattern_cells:
                continue
            yield neighbour

    def _neighbour(self, cell: Cell, direction: Direction) -> Cell:
        offset = direction.step
        return cell[0] + offset[0], cell[1] + offset[1]

    def _open_wall(self, cell: Cell, neighbour: Cell) -> None:
        direction = self._direction_between(cell, neighbour)
        if direction is None:
            raise ValueError("Cells are not adjacent.")
        self.grid[cell[0]][cell[1]] &= ~direction
        self.grid[neighbour[0]][neighbour[1]] &= ~direction.opposite

    def _close_wall(self, cell: Cell, neighbour: Cell) -> None:
        direction = self._direction_between(cell, neighbour)
        if direction is None:
            raise ValueError("Cells are not adjacent.")
        self.grid[cell[0]][cell[1]] |= direction
        self.grid[neighbour[0]][neighbour[1]] |= direction.opposite

    def _direction_between(self, first: Cell, second: Cell) -> Optional[Direction]:
        delta = second[0] - first[0], second[1] - first[1]
        for direction in _DIRECTION_ORDER:
            if direction.step == delta:
                return direction
        return None

    def _add_playable_loops(self) -> None:
        self._ensure_borders()
        candidates = [
            (cell, direction)
            for cell in self._non_pattern_cells()
            for direction in _DIRECTION_ORDER
            if self._can_remove_wall(cell, direction)
        ]
        self.random.shuffle(candidates)
        loops = 0
        for cell, direction in candidates:
            if loops >= 2:
                break
            neighbour = self._neighbour(cell, direction)
            original_cell = self.grid[cell[0]][cell[1]]
            original_neighbour = self.grid[neighbour[0]][neighbour[1]]
            self._open_wall(cell, neighbour)
            if self._has_forbidden_open_area() or not self._path_exists():
                self.grid[cell[0]][cell[1]] = original_cell
                self.grid[neighbour[0]][neighbour[1]] = original_neighbour
                continue
            loops += 1
        if loops < 2:
            raise ValueError(
                "Could not create a non-perfect maze with enough independent routes."
            )

    def _ensure_borders(self) -> None:
        for row in range(self.height):
            for col in range(self.width):
                if (row, col) in self.pattern_cells:
                    continue
                if row == 0:
                    self.grid[row][col] |= Direction.NORTH
                if row == self.height - 1:
                    self.grid[row][col] |= Direction.SOUTH
                if col == 0:
                    self.grid[row][col] |= Direction.WEST
                if col == self.width - 1:
                    self.grid[row][col] |= Direction.EAST

    def _can_remove_wall(self, cell: Cell, direction: Direction) -> bool:
        neighbour = self._neighbour(cell, direction)
        if not self._in_bounds(neighbour):
            return False
        if neighbour in self.pattern_cells:
            return False
        if not (self.grid[cell[0]][cell[1]] & direction):
            return False
        return True

    def _non_pattern_cells(self) -> Iterable[Cell]:
        return (
            (row, col)
            for row in range(self.height)
            for col in range(self.width)
            if (row, col) not in self.pattern_cells
        )

    def _has_forbidden_open_area(self) -> bool:
        for row in range(self.height - 2):
            for col in range(self.width - 2):
                if self._is_forbidden_3x3_block(row, col):
                    return True
        return False

    def _is_forbidden_3x3_block(self, row: int, col: int) -> bool:
        cells = [(r, c) for r in range(row, row + 3) for c in range(col, col + 3)]
        if any(cell in self.pattern_cells for cell in cells):
            return False
        for dr in range(3):
            for dc in range(2):
                a = (row + dr, col + dc)
                b = (row + dr, col + dc + 1)
                if self._has_wall(a, b):
                    return False
        for dr in range(2):
            for dc in range(3):
                a = (row + dr, col + dc)
                b = (row + dr + 1, col + dc)
                if self._has_wall(a, b):
                    return False
        return True

    def _has_wall(self, cell: Cell, neighbour: Cell) -> bool:
        direction = self._direction_between(cell, neighbour)
        if direction is None:
            return True
        return bool(self.grid[cell[0]][cell[1]] & direction)

    def _seal_pattern_cells(self) -> None:
        for cell in self.pattern_cells:
            self.grid[cell[0]][cell[1]] = int(ALL_WALLS)
            for direction in _DIRECTION_ORDER:
                neighbour = self._neighbour(cell, direction)
                if self._in_bounds(neighbour):
                    self.grid[neighbour[0]][neighbour[1]] |= direction.opposite

    def _path_exists(self) -> bool:
        return bool(self._shortest_path())

    def _shortest_path(self) -> List[Cell]:
        queue = deque([self.entry])
        visited: Dict[Cell, Optional[Cell]] = {self.entry: None}
        while queue:
            current = queue.popleft()
            if current == self.exit:
                break
            for direction in _DIRECTION_ORDER:
                if self.grid[current[0]][current[1]] & direction:
                    continue
                next_cell = self._neighbour(current, direction)
                if not self._in_bounds(next_cell):
                    continue
                if next_cell in self.pattern_cells:
                    continue
                if next_cell in visited:
                    continue
                queue.append(next_cell)
                visited[next_cell] = current
        if self.exit not in visited:
            return []
        path: List[Cell] = []
        cursor = self.exit
        while cursor is not None:
            path.append(cursor)
            cursor = visited[cursor]
        return list(reversed(path))
