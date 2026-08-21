import random
from collections import deque
from typing import Dict, List, Optional, Set, Tuple, Deque

GREEN = "\033[92m"
RED = "\033[91m"
GRAY = "\033[90m"
BLUE = "\033[94m"
RESET = "\033[0m"

WALL_COLORS: List[str] = [
    "\033[97m",
    "\033[96m",
    "\033[95m",
    "\033[93m",
    "\033[92m",
    "\033[94m",
]

PATTERN_COLORS_FOR_42: List[str] = [
    "\033[91m",
    "\033[93m",
    "\033[92m",
    "\033[96m",
    "\033[95m",
    "\033[94m",
]

PATH_COLORS: List[str] = [
    "\033[92m",
    "\033[96m",
    "\033[94m",
    "\033[93m",
    "\033[95m",
]


class MazeGenerationError(Exception):
    """
    Raised when the maze cannot be generated or
    solved with the given parameters.
    """


class MazeGenerator:
    """Generates and solves rectangular mazes with
    a hexadecimal wall encoding."""

    directions: Dict[str, int] = {"N": 1, "E": 2, "S": 4, "W": 8}
    
    opposite: Dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}

    _FOUR = [
        "█ █",
        "█ █",
        "███",
        "  █",
        "  █",
    ]

    _TWO = [
        "███",
        "  █",
        "███",
        "█  ",
        "███",
    ]

    _PATTERN_42 = [f"{row4} {row2}" for row4, row2 in zip(_FOUR, _TWO)]

    def get_delta(self, direction: str) -> Tuple[int, int]:
        """Return the (dx, dy) offset for a compass direction."""
        if direction == "N":
            return (0, -1)
        elif direction == "S":
            return (0, 1)
        elif direction == "E":
            return (1, 0)
        elif direction == "W":
            return (-1, 0)

        raise ValueError(f"Invalid direction: {direction}")

    def __init__(
        self,
        height: int,
        width: int,
        entry: Tuple[int, int],
        maze_exit: Tuple[int, int],
        seed: Optional[int] = None
    ) -> None:
        """Initialize an empty (fully walled) maze
        with the given size, entry, and exit.
        Raises MazeGenerationError if dimensions or entry/exit are invalid.
        """
        if height <= 0 or width <= 0:
            raise MazeGenerationError
            (
                "height and width must be positive values"
            )
        if entry == maze_exit:
            raise MazeGenerationError(
                "entry and exit must be in different cells")

        self.height = height
        self.width = width
        self.entry = entry
        self.maze_exit = maze_exit
        self.blocked_cells: Set[Tuple[int, int]] = set()
        self.grid: List[List[int]] = [
            [15 for _ in range(self.width)]
            for _ in range(self.height)
        ]
        self.seed = (
            seed
            if seed is not None
            else random.SystemRandom().randrange(2**31)
        )
        self.rng = random.Random(self.seed)
        self.wall_color_index = 0
        self.pattern_color_index = 0
        self.path_color_index = 0

    def in_bounds(self, x: int, y: int) -> bool:
        """Check whether a coordinate lies inside the maze grid."""
        return 0 <= x < self.width and 0 <= y < self.height

    def neighbor(
        self,
        x: int,
        y: int,
        direction: str
    ) -> Optional[Tuple[int, int]]:

        """
        Return the neighboring coordinate in
        a direction, or None if out of bounds.
        """

        dx, dy = self.get_delta(direction)
        nx = x + dx
        ny = y + dy
        if self.in_bounds(nx, ny):
            return (nx, ny)
        return None

    def has_wall(self, x: int, y: int, direction: str) -> bool:
        """Check whether a given cell has a closed wall in a direction."""
        return bool(self.grid[y][x] & self.directions[direction])

    def remove_wall(self, x: int, y: int, direction: str) -> None:
        """Open a wall between a cell and its neighbor,
        keeping both sides coherent."""

        self.grid[y][x] &= ~self.directions[direction]
        nb = self.neighbor(x, y, direction)
        if nb is not None:
            nx, ny = nb
            self.grid[ny][nx] &= ~self.directions[self.opposite[direction]]

    def add_wall(self, x: int, y: int, direction: str) -> None:
        """Close a wall between a cell and its neighbor,
        keeping both sides coherent."""
        self.grid[y][x] |= self.directions[direction]
        nb = self.neighbor(x, y, direction)
        if nb is not None:
            nb_x, nb_y = nb
            self.grid[nb_y][nb_x] |= self.directions[self.opposite[direction]]

    def enforce_border_walls(self) -> None:
        """Ensure every outer-edge cell has its outward-facing walls closed."""
        for x in range(self.width):
            self.grid[0][x] |= self.directions["N"]
            self.grid[self.height - 1][x] |= self.directions["S"]
        for y in range(self.height):
            self.grid[y][0] |= self.directions["W"]
            self.grid[y][self.width - 1] |= self.directions["E"]

    def valid_moves(
        self, x: int, y: int, visited: Set[Tuple[int, int]]
    ) -> List[Tuple[Tuple[int, int], str]]:
        """List in-bounds, non-blocked, not-yet-visited neighbors of a cell."""
        result: List[Tuple[Tuple[int, int], str]] = []
        for direction in self.directions:
            nb = self.neighbor(x, y, direction)
            if (
                nb is not None
                and nb not in visited
                and nb not in self.blocked_cells
            ):
                result.append((nb, direction))
        return result

    def get_open_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """List neighbors of a cell reachable through an already-open wall."""
        result: List[Tuple[int, int]] = []
        for direction in self.directions:
            if not self.has_wall(x, y, direction):
                nb = self.neighbor(x, y, direction)
                if nb is not None and nb not in self.blocked_cells:
                    result.append(nb)
        return result

    def is_dead_end(self, x: int, y: int) -> bool:
        """Check whether a cell has exactly
        one open side (three closed walls)."""
        return bin(self.grid[y][x]).count("1") == 3

    def count_dead_ends(self) -> int:
        """Count the number of dead-end cells in the maze."""
        count = 0
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.blocked_cells:
                    continue
                if self.is_dead_end(x, y):
                    count += 1
        return count

    def reduce_dead_ends(self) -> None:
        """Open extra walls at dead ends to
        create loops and reduce their count."""
        while self.count_dead_ends() > 2:
            dead_ends = []
            for y in range(self.height):
                for x in range(self.width):
                    if (x, y) in self.blocked_cells:
                        continue
                    if self.is_dead_end(x, y):
                        dead_ends.append((x, y))
            if not dead_ends:
                break

            x, y = self.rng.choice(dead_ends)
            directions = list(self.directions.keys())
            self.rng.shuffle(directions)

            opened = False
            for direction in directions:
                nb = self.neighbor(x, y, direction)
                if nb is None:
                    continue
                if nb in self.blocked_cells:
                    continue
                if not self.has_wall(x, y, direction):
                    continue
                self.remove_wall(x, y, direction)
                opened = True
                break

            if not opened:
                break
    def _protected_cells(self) -> Set[Tuple[int, int]]:
        """Cells the "42" pattern must never cover: entry, exit,
        the four corners, and the center."""
        return {
            self.entry,
            self.maze_exit,
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            (self.width // 2, self.height // 2),
        }

    def _fold_or_reject_isolated(
        self, pattern: Set[Tuple[int, int]], pocket_limit: int = 6
    ) -> Set[Tuple[int, int]]:
        """Handle non-blocked cells unreachable from entry via plain grid
        adjacency (ignoring walls, since none exist yet at this stage).

        Small enclosed pockets (typography artifacts inside a digit
        stroke, e.g. the gap inside a "4") are folded into the pattern,
        since carving could never reach them anyway. If the unreachable
        area is large, the pattern itself is bisecting the maze into two
        separate regions -- in that case the whole pattern is dropped
        rather than swallowing half the maze into "blocked".
        """
        visited: Set[Tuple[int, int]] = {self.entry}
        queue: Deque[Tuple[int, int]] = deque([self.entry])
        while queue:
            x, y = queue.popleft()
            for direction in self.directions:
                nb = self.neighbor(x, y, direction)
                if nb is not None and nb not in visited and nb not in pattern:
                    visited.add(nb)
                    queue.append(nb)

        all_cells = {(x, y) for y in range(self.height) for x in range(self.width)}
        non_blocked = all_cells - pattern
        isolated = non_blocked - visited

        if len(isolated) > pocket_limit:
            print("Warning: '42' pattern would split the maze, skipping it.")
            return set()

        return pattern | isolated

    def embed_42_pattern(self) -> Set[Tuple[int, int]]:

        pattern = set()
        
        scale = max(1, min(self.width, self.height) // 20)

        rows = [
            "█ █ ███",
            "█ █   █",
            "███ ███",
            "  █ █  ",
            "  █ ███",
        ]
        pattern_height = len(rows)
        pattern_width = len(rows[0])
        start_x = (self.width - pattern_width) // 2
        start_y = (self.height - pattern_height) // 2

        for y, row in enumerate(rows):

            for x, char in enumerate(row):

                if char == "█":

                    for dy in range(scale):

                        for dx in range(scale):

                            pattern.add(
                                (
                                    start_x + x * scale + dx,
                                    start_y + y * scale + dy
                                )
                            )

        pattern -= self._protected_cells()
        return self._fold_or_reject_isolated(pattern)

    def carve_perfect_maze(self) -> None:
        """Carve a perfect maze (single path, no loops)
        via randomized backtracking."""
        if self.width >= 8 and self.height >= 5:
            self.blocked_cells = self.embed_42_pattern()
        else:
            self.blocked_cells = set()


        if self.entry in self.blocked_cells:
            raise MazeGenerationError(
                "Error: Entry cannot be inside the 42 pattern"
            )

        if self.maze_exit in self.blocked_cells:
            raise MazeGenerationError(
                "Error: Exit cannot be inside the 42 pattern"
            )

        start = self.entry
        visited: Set[Tuple[int, int]] = {start}
        stack: List[Tuple[int, int]] = [start]

        while stack:
            x, y = stack[-1]
            moves = self.valid_moves(x, y, visited)
            if moves:
                (next_x, next_y), direction = self.rng.choice(moves)
                self.remove_wall(x, y, direction)
                visited.add((next_x, next_y))
                stack.append((next_x, next_y))
            else:
                stack.pop()

        self.enforce_border_walls()

    def carve_pacman_maze(self) -> None:
        """Carve a loop-rich, low-dead-end maze
        suitable for a Pac-Man-like game."""
        self.carve_perfect_maze()
        self.reduce_dead_ends()
        self._ensure_min_loops(2)
        self._open_corners_and_center()
        self.enforce_border_walls()

    def _bfs_reachable(self, start: Tuple[int, int]) -> Set[Tuple[int, int]]:
        """Return the set of cells reachable
        from a starting cell via open walls."""
        visited: Set[Tuple[int, int]] = {start}
        queue: Deque[Tuple[int, int]] = deque([start])
        while queue:
            x, y = queue.popleft()
            for nb in self.get_open_neighbors(x, y):
                if nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
        return visited

    def _is_fully_connected(self) -> bool:
        """Check that every non-blocked cell
        is reachable from the entry."""
        reachable = self._bfs_reachable(self.entry)
        total_open_cells = self.width * self.height - len(self.blocked_cells)
        return len(reachable) == total_open_cells

    def solve(self) -> List[Tuple[int, int]]:
        """Find the shortest path from entry
        to exit using breadth-first search."""
        queue: Deque[Tuple[int, int]] = deque([self.entry])
        parent: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {
            self.entry: None}

        while queue:
            current_cell = queue.popleft()
            if current_cell == self.maze_exit:
                break
            x, y = current_cell
            for nb in self.get_open_neighbors(x, y):
                if nb not in parent:
                    parent[nb] = current_cell
                    queue.append(nb)

        if self.maze_exit not in parent:
            raise MazeGenerationError("No path found")

        path: List[Tuple[int, int]] = []
        current: Optional[Tuple[int, int]] = self.maze_exit
        while current is not None:
            path.append(current)
            current = parent[current]
        path.reverse()
        return path

    def path_to_directions(self, path: List[Tuple[int, int]]) -> List[str]:
        """Convert a list of coordinates into N/E/S/W movement directions."""
        directions = []
        for i in range(len(path) - 1):
            x1, y1 = path[i]
            x2, y2 = path[i + 1]
            if x2 > x1:
                directions.append("E")
            elif x2 < x1:
                directions.append("W")
            elif y2 > y1:
                directions.append("S")
            elif y2 < y1:
                directions.append("N")
        return directions

    def export_maze(self, filename: str) -> None:
        """Export maze structure to hexadecimal format."""

        with open(filename, "w") as file:

            for y in range(self.height):
                line = ""

                for x in range(self.width):

                    value = 0

                    if self.has_wall(x, y, "N"):
                        value |= 1

                    if self.has_wall(x, y, "E"):
                        value |= 2

                    if self.has_wall(x, y, "S"):
                        value |= 4

                    if self.has_wall(x, y, "W"):
                        value |= 8

                    line += format(value, "X")

                file.write(line + "\n")

            file.write("\n")

            file.write(
                f"{self.entry[0]},{self.entry[1]}\n"
            )

            file.write(
                f"{self.maze_exit[0]},{self.maze_exit[1]}\n"
            )

    def rotate_wall_color(self) -> None:
        """Cycle to the next wall color in the palette."""
        self.wall_color_index = (self.wall_color_index + 1) % len(WALL_COLORS)

    def rotate_pattern_color(self) -> None:
        """Cycle to the next "42" pattern color in the palette."""
        self.pattern_color_index = (
            self.pattern_color_index + 1
        ) % len(PATTERN_COLORS_FOR_42)

    def rotate_path_color(self) -> None:
        """Cycle to the next solution-path color in the palette."""
        self.path_color_index = (self.path_color_index + 1) % len(PATH_COLORS)

    def print_ascii_maze(
        self,
        path: Optional[List[Tuple[int, int]]] = None
    ) -> None:
        """Render the maze as colored Unicode box-art."""

        w_v = "║"
        w_h = "═══"
        empty_h = "   "
        empty_v = " "
        pac_dot = " · "

        path_ic = " ◉ "
        entry_ic = " ◙ "
        exit_ic = " X "

        path_cells = path or []

        top = WALL_COLORS[self.wall_color_index] + "╔" + RESET

        for x in range(self.width):
            if self.has_wall(x, 0, "N"):
                top += (
                    WALL_COLORS[self.wall_color_index]
                    + w_h
                    + RESET
                )
            else:
                top += empty_h

            if x != self.width - 1:
                top += WALL_COLORS[self.wall_color_index] + "╦" + RESET

        top += WALL_COLORS[self.wall_color_index] + "╗" + RESET
        print(top)

        for y in range(self.height):

            middle = ""

            for x in range(self.width):

                if self.has_wall(x, y, "W"):
                    middle += (
                        WALL_COLORS[self.wall_color_index]
                        + w_v
                        + RESET
                    )
                else:
                    middle += empty_v

                cell = (x, y)

                if cell == self.entry:
                    middle += entry_ic
                elif cell == self.maze_exit:
                    middle += exit_ic
                elif cell in self.blocked_cells:
                    middle += (
                        PATTERN_COLORS_FOR_42[
                            self.pattern_color_index
                        ]
                        + " █ "
                        + RESET
                    )
                elif cell in path_cells:
                    middle += (
                        PATH_COLORS[
                            self.path_color_index
                        ]
                        + path_ic
                        + RESET
                    )
                else:
                    middle += pac_dot

            if self.has_wall(self.width - 1, y, "E"):
                middle += (
                    WALL_COLORS[self.wall_color_index]
                    + w_v
                    + RESET
                )
            else:
                middle += empty_v

            print(middle)

            if y != self.height - 1:
                separator = WALL_COLORS[self.wall_color_index] + "╠" + RESET

                for x in range(self.width):

                    if self.has_wall(x, y, "S"):
                        separator += (
                            WALL_COLORS[self.wall_color_index]
                            + w_h
                            + RESET
                        )
                    else:
                        separator += empty_h

                    if x != self.width - 1:
                        separator += (
                            WALL_COLORS[self.wall_color_index]
                            + "╬"
                            + RESET
                        )

                separator += WALL_COLORS[self.wall_color_index] + "╣" + RESET
                print(separator)

        bottom = WALL_COLORS[self.wall_color_index] + "╚" + RESET

        for x in range(self.width):

            if self.has_wall(
                x,
                self.height - 1,
                "S"
            ):
                bottom += (
                    WALL_COLORS[self.wall_color_index]
                    + w_h
                    + RESET
                )
            else:
                bottom += empty_h

            if x != self.width - 1:
                bottom += WALL_COLORS[self.wall_color_index] + "╩" + RESET

        bottom += WALL_COLORS[self.wall_color_index] + "╝" + RESET
        print(bottom)

    def print_42_pattern(self) -> None:
        """Print the standalone "42" pattern
        bitmap using Unicode blocks."""
        for row in self._PATTERN_42:
            print(row)

    def is_pattern_cell(self, x: int, y: int) -> bool:
        """Check whether a coordinate
        belongs to the "42" pattern."""
        return (x, y) in self.blocked_cells

    def check_pacman_open_cells(self) -> bool:
        """Check that the four corners and the
        center cell are all open corridors."""
        cells = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            (self.width // 2, self.height // 2),
        ]

        for x, y in cells:
            if (x, y) in self.blocked_cells:
                return False

            open_sides = 0
            for direction in self.directions:
                nb = self.neighbor(x, y, direction)
                if nb is not None and not self.has_wall(x, y, direction):
                    open_sides += 1

            if open_sides == 0:
                return False

        return True

    def count_independent_loops(self) -> int:
        """Count independent loops via edges - (reachable_nodes - 1)."""
        reachable = self._bfs_reachable(self.entry)
        edges = 0
        for x, y in reachable:
            for direction in ("E", "S"):
                if not self.has_wall(x, y, direction):
                    nb = self.neighbor(x, y, direction)
                    if nb is not None and nb in reachable:
                        edges += 1
        return edges - (len(reachable) - 1)

    def has_wide_open_area(self) -> bool:
        """Check whether any fully-open 3x3 block of cells exists."""
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                cells = [(x + dx, y + dy) for dy in range(3) for dx in range(3)]
                if any(c in self.blocked_cells for c in cells):
                    continue
                fully_open = True
                for dy in range(3):
                    for dx in range(3):
                        cx, cy = x + dx, y + dy
                        if dx < 2 and self.has_wall(cx, cy, "E"):
                            fully_open = False
                        if dy < 2 and self.has_wall(cx, cy, "S"):
                            fully_open = False
                if fully_open:
                    return True
        return False

    def _ensure_min_loops(self, min_loops: int = 2, max_attempts: int = 500) -> None:
        """Open extra walls at random until at least min_loops independent
        loops exist, without creating a fully-open 3x3 block."""
        attempts = 0
        while self.count_independent_loops() < min_loops and attempts < max_attempts:
            attempts += 1
            x = self.rng.randrange(self.width)
            y = self.rng.randrange(self.height)
            if (x, y) in self.blocked_cells:
                continue
            direction = self.rng.choice(list(self.directions.keys()))
            if not self.has_wall(x, y, direction):
                continue
            nb = self.neighbor(x, y, direction)
            if nb is None or nb in self.blocked_cells:
                continue
            self.remove_wall(x, y, direction)
            if self.has_wide_open_area():
                self.add_wall(x, y, direction)

    def _open_corners_and_center(self) -> None:
        """Force the four corners and the center cell to be open corridors."""
        targets = [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
            (self.width // 2, self.height // 2),
        ]
        for x, y in targets:
            if (x, y) in self.blocked_cells:
                continue
            if self.get_open_neighbors(x, y):
                continue
            for direction in self.directions:
                nb = self.neighbor(x, y, direction)
                if nb is not None and nb not in self.blocked_cells:
                    self.remove_wall(x, y, direction)
                    break


if __name__ == "__main__":
    gen = MazeGenerator(16, 16, (0, 0), (15, 15), 42)
    gen.carve_perfect_maze()
    path = gen.solve()
    gen.print_ascii_maze(path)

    """
    gen = MazeGenerator(3, 3, (0, 0), (2, 2))

    print("before:", gen.grid[0][0], bin(gen.grid[0][0]))

    gen.grid[0][0] &= ~gen.directions["E"WIDTH=10
HEIGHT=10
ENTRY=0,0
EXIT=9,9
OUTPUT_FILE=maze.txt
PERFECT=True]
    gen.grid[1][0] &= ~gen.directions["N"]
    gen.grid[2][0] &= ~gen.directions["S"]
    gen.grid[2][1] &= ~gen.directions["W"]

    print(gen.grid)
    for i in range(len(gen.grid)):
        for j in range(len(gen.grid[i])):
            print(gen.grid[i][j], bin(gen.grid[i][j]))
            """
