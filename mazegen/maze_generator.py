import random
from typing import Dict, List, Optional, Set, Tuple, Deque
from collections import deque

class MazeGenerationError(Exception):
    """Raised when the maze cannot be generated or solved with the given parameters."""


class MazeGenerator:
    """Generates and solves rectangular mazes with a hexadecimal wall encoding.

    Attributes:
        height: Number of rows.
        width: Number of columns.
        entry: (x, y) coordinate of the maze entrance.
        maze_exit: (x, y) coordinate of the maze exit.
        grid: height x width matrix of 4-bit wall values.
        blocked_cells: Cells permanently closed (e.g. the "42" pattern).
        seed: RNG seed used for this maze, for reproducibility.
    """
    directions: Dict[str, int] = {"N": 1, "E": 2, "S": 4, "W": 8}

    opposite: Dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}

    _PATTERN_42 = [
        [1, 0, 1, 0, 1, 1, 1],
        [1, 0, 1, 0, 0, 0, 1],
        [1, 1, 1, 0, 1, 1, 1],
        [0, 0, 1, 0, 1, 0, 0],
        [0, 0, 1, 0, 1, 1, 1],
    ]

    def get_delta(self, direction: str) -> Tuple[int, int]:
        if direction == "N":
            return (0, -1)
        elif direction == "S":
            return (0, 1)
        elif direction == "E":
            return (1, 0)
        elif direction == "W":
            return (-1, 0)

        raise ValueError(f"Invalid direction: {direction}")

    def __init__(self, height: int, width: int, entry: Tuple[int, int],
                 maze_exit: Tuple[int, int], seed: Optional[int] = None) -> None:
        """Initialize an empty (fully walled) maze.

        Args:
            height: Number of rows (must be > 0).
            width: Number of columns (must be > 0).
            entry: (x, y) coordinate of the entrance.
            maze_exit: (x, y) coordinate of the exit.
            seed: Optional RNG seed for reproducible generation. If omitted,
                a random seed is chosen and stored on ``self.seed`` so it can
                be logged for later reproduction.

        Raises:
            MazeGenerationError: If dimensions or entry/exit are invalid.
        """
        if height <= 0 or width <= 0:
            raise MazeGenerationError("height and width must be positive values")

        if entry == maze_exit:
            raise MazeGenerationError("entry and exit must be in different cells")

        self.height = height
        self.width = width
        self.entry = entry
        self.maze_exit = maze_exit
        self.blocked_cells: Set[Tuple[int, int]] = set()
        self.grid: List[List[int]] = [[15 for _ in range(self.width)] for _ in range(self.height)]
        self.seed = seed if seed is not None else random.SystemRandom().randrange(2**31)
        self.rng = random.Random(self.seed)

    def in_bounds(self, x: int, y: int) -> bool:
        """
        Check if a coordinate lies inside the maze grid.

        Args:
            x: Column index.
            y: Row index.

        Returns:
            True if (x, y) is a valid cell inside the maze bounds.
        """
        if 0 <= x < self.width and 0 <= y < self.height:
            return True
        else:
            return False

    def neighbor(self, x: int, y: int, direction: str) -> Optional[Tuple[int, int]]:
        """Return the neighboring coordinate in a direction, or None if out of bounds.

        Args:
            x: Column index of the current cell.
            y: Row index of the current cell.
            direction: One of "N", "E", "S", "W".

        Returns:
            The neighbor's (x, y) coordinate, or None if it falls outside the grid.
        """
        dx, dy = self.get_delta(direction)
        nx = x + dx
        ny = y + dy
        if self.in_bounds(nx, ny):
            return (nx, ny)
        return None

    def has_wall(self, x: int, y: int, direction: str) -> bool:
        """Check whether a given cell has a closed wall in a direction.

        Args:
            x: Column index of the cell.
            y: Row index of the cell.
            direction: One of "N", "E", "S", "W".

        Returns:
            True if the wall bit is set (closed) for that cell/direction.
        """
        return bool(self.grid[y][x] & self.directions[direction])

    def remove_wall(self, x: int, y: int, direction: str) -> None:
        """Open a wall between a cell and its neighbor in the given direction.

        Clears the wall bit on both sides of the shared boundary, keeping the
        grid coherent (a neighbor is only touched if it exists in bounds).

        Args:
            x: Column index of the cell.
            y: Row index of the cell.
            direction: Direction of the wall to remove, relative to (x, y).
        """
        self.grid[y][x] &= ~self.directions[direction]
        nb = self.neighbor(x, y, direction)
        if nb is not None:
            nx, ny = nb
            self.grid[ny][nx] &= ~self.directions[self.opposite[direction]]

    def add_wall(self, x: int, y: int, direction: str) -> None:
        """Close a wall between a cell and its neighbor, keeping both sides coherent."""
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

    def valid_moves(self, x: int, y: int, visited: Set[Tuple[int, int]]
                     ) -> List[Tuple[Tuple[int, int], str]]:
        """List in-bounds, non-blocked, not-yet-visited neighbors of a cell.

        Args:
            x: Column index of the current cell.
            y: Row index of the current cell.
            visited: Set of already-visited coordinates.

        Returns:
            A list of ((nx, ny), direction) pairs reachable from (x, y).
        """
        result: List[Tuple[Tuple[int, int], str]] = []
        for direction in self.directions:
            nb = self.neighbor(x, y, direction)
            if nb is not None and nb not in visited and nb not in self.blocked_cells:
                result.append((nb, direction))
        return result

    def get_open_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """List neighbors of a cell reachable through an already-open wall."""
        result: List[Tuple[int, int]] = []
        for direction in self.directions:
            if not self.has_wall(x, y, direction):
                nb = self.neighbor(x, y, direction)
                if nb is not None:
                    result.append(nb)
        return result

    def is_dead_end(self, x: int, y: int) -> bool:
        """Check whether a cell has exactly one open side (three closed walls)."""
        return bin(self.grid[y][x]).count("1") == 3

    def embed_42_pattern(self) -> None:
        """Embed the '42' pattern in the center if grid size permits."""
        pat_h = len(self._PATTERN_42)
        pat_w = len(self._PATTERN_42[0])

        if self.width < pat_w or self.height < pat_h:
            return

        start_x = (self.width - pat_w) // 2
        start_y = (self.height - pat_h) // 2

        for r in range(pat_h):
            for c in range(pat_w):
                if self._PATTERN_42[r][c] == 1:
                    pos = (start_x + c, start_y + r)
                    if pos not in (self.entry, self.maze_exit):
                        self.blocked_cells.add(pos)
                        self.grid[pos[1]][pos[0]] = 15  # Keep fully closed

    def carve_perfect_maze(self) -> None:
        """Generate a perfect maze using randomized depth-first search.
    
        The algorithm starts from the entry cell and recursively explores
        random unvisited neighbors while removing walls between connected
        cells. Backtracking is used when no available neighbors remain.
    
        Raises:
            MazeGenerationError: If the maze cannot be generated correctly.
        """
        self.embed_42_pattern()
    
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
        """Carve a non-perfect maze with loops and corridors."""
        self.carve_perfect_maze()

        # Extra loops based on size
        extra_loops = max(2, (self.width * self.height) // 12)
        removed = 0

        while removed < extra_loops:
            rx = self.rng.randint(1, self.width - 2)
            ry = self.rng.randint(1, self.height - 2)

            if (rx, ry) in self.blocked_cells:
                continue

            direction = self.rng.choice(list(self.directions.keys()))
            if self.has_wall(rx, ry, direction):
                nb = self.neighbor(rx, ry, direction)
                if nb and nb not in self.blocked_cells:
                    self.remove_wall(rx, ry, direction)
                    removed += 1

        self.enforce_border_walls()

    def _bfs_reachable(self, start: Tuple[int, int]) -> Set[Tuple[int, int]]:
        """Return the set of cells reachable from a starting cell."""
        visited: Set[Tuple[int, int]] = {start}
        queue: Deque[Tuple[int, int]] = Deque([start])  # see note below
        while queue:
            x, y = queue.popleft()
            for nb in self.get_open_neighbors(x, y):
                if nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
        return visited

    def _is_fully_connected(self) -> bool:
        """Check that every non-blocked cell is reachable from the entry."""
        reachable = self._bfs_reachable(self.entry)
        total_open_cells = self.width * self.height - len(self.blocked_cells)
        return len(reachable) == total_open_cells


if __name__ == "__main__":
    gen = MazeGenerator(3, 3, (0, 0), (2, 2))

    print("before:", gen.grid[0][0], bin(gen.grid[0][0]))

    gen.grid[0][0] &= ~gen.directions["E"]
    gen.grid[1][0] &= ~gen.directions["N"]
    gen.grid[2][0] &= ~gen.directions["S"]
    gen.grid[2][1] &= ~gen.directions["W"]

    print(gen.grid)
    for i in range(len(gen.grid)):
        for j in range(len(gen.grid[i])):
            print(gen.grid[i][j], bin(gen.grid[i][j]))