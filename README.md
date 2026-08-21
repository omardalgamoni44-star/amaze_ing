*This activity has been created as part of the 42 curriculum by oaldalgm, amigdadi *

# A-Maze-ing

## Description

**A-Maze-ing** is a Python maze generator, solver, exporter, and terminal visualizer developed as part of the 42 curriculum.

The program reads a configuration file, validates the requested maze settings, generates either a perfect maze or a loop-rich maze, computes a shortest path from the entry to the exit, exports the maze using hexadecimal wall encoding, and displays it interactively in the terminal.

The project is designed around a reusable `MazeGenerator` class so the maze-generation logic can be packaged and installed in another Python project.

Main capabilities include:

- Random maze generation
- Reproducible generation through an optional `SEED`
- `PERFECT=True` mode using randomized DFS / Recursive Backtracking
- `PERFECT=False` mode with additional openings to create loops and reduce dead ends
- Shortest-path solving using Breadth-First Search (BFS)
- A visible `42` pattern made from fully closed cells when the maze is large enough
- Hexadecimal wall encoding
- Interactive terminal visualization
- Maze regeneration
- Show / hide shortest path
- Wall, path, and `42` color rotation
- Reusable `mazegen` Python package
- Type hints, docstrings, `flake8`, and `mypy` support

---

## Instructions

### Requirements

- Python 3.10 or later
- `pip`
- `make`
- `flake8`
- `mypy`
- `build` for rebuilding the reusable Python package

### Installation

Install the project in editable mode:

```bash
make install
```

Equivalent command:

```bash
pip3 install -e .
```

### Run

Using the Makefile:

```bash
make run
```

Or directly:

```bash
python3 a_maze_ing.py config.txt
```

The program expects exactly one configuration-file argument when launched directly.

### Debug

```bash
make debug
```

This runs the main program through Python's built-in `pdb` debugger.

### Lint

```bash
make lint
```

The lint rule runs:

```bash
flake8 .
mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
```

Optional stricter check:

```bash
make lint-strict
```

### Clean

```bash
make clean
```

This removes Python cache and mypy cache directories.

---

## Configuration File Format

The configuration file contains one `KEY=VALUE` pair per line.

Blank lines are ignored. Lines beginning with `#` are treated as comments.

### Example

```txt
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

### Configuration Keys

| Key | Description | Required |
|---|---|---|
| `WIDTH` | Maze width in cells | Yes |
| `HEIGHT` | Maze height in cells | Yes |
| `ENTRY` | Entry coordinates in `x,y` format | Yes |
| `EXIT` | Exit coordinates in `x,y` format | Yes |
| `OUTPUT_FILE` | Output maze filename | Yes |
| `PERFECT` | `True` for a perfect maze, `False` for loop-rich mode | Yes |
| `SEED` | Integer seed used for reproducible generation | No |

### Validation

The program checks, among other things:

- Missing required keys
- Empty required values
- Invalid integer values
- Invalid coordinate format
- Entry or exit outside the maze bounds
- Entry and exit being the same cell
- Invalid `PERFECT` values
- Invalid configuration lines
- Duplicate configuration keys
- Excessively large dimensions

Errors are reported with a clear message instead of intentionally allowing an unhandled crash.

---

## Maze Generation

### Perfect Maze

When:

```txt
PERFECT=True
```

the project uses **randomized Depth-First Search with backtracking**, also known as the **Recursive Backtracker** algorithm.

The algorithm starts from the entry cell, repeatedly chooses a random unvisited neighboring cell, removes the wall between the two cells, and continues forward. When no unvisited neighbor is available, it backtracks until another branch can be explored.

This creates a spanning-tree-style maze with no loops among the generated corridor cells.

### Why We Chose Recursive Backtracking

We chose this algorithm because:

- Its behavior is straightforward to understand and explain
- It naturally creates long, winding corridors
- It guarantees connectivity when all available maze cells are visited
- It naturally produces a perfect maze structure before extra openings are added
- It works well with a wall-based grid representation
- It was a useful way to practice graph traversal, stacks, randomness, and backtracking

### Imperfect / Pac-Man-Like Mode

When:

```txt
PERFECT=False
```

the generator first creates the maze structure and then opens additional walls to create loops and reduce dead ends.

The purpose of this mode is to produce a more game-like board with alternative routes instead of a single tree-shaped route network.

---

## The `42` Pattern

When the maze is large enough, a visible `42` pattern is placed near the center of the maze.

The pattern is built from fully closed cells. These cells are marked as blocked so the maze-generation algorithm works around them instead of carving through them.

If the dimensions are too small to contain the complete pattern, the pattern cannot be embedded.

---

## Maze Solving

The shortest path from the configured entry to the exit is found using **Breadth-First Search (BFS)**.

BFS was chosen because the maze is treated as an unweighted graph. BFS explores reachable cells layer by layer, so the first discovered route to the exit is a shortest route.

During the search, the program stores parent relationships. Once the exit is reached, the path is reconstructed by following parents backward from the exit to the entry and then reversing the result.

The coordinate path is also converted into movement letters:

- `N` = North
- `E` = East
- `S` = South
- `W` = West

---

## Maze Wall Representation

Every maze cell stores four wall bits:

| Bit | Direction |
|---|---|
| 0 | North |
| 1 | East |
| 2 | South |
| 3 | West |

The corresponding values are:

```txt
North = 1
East  = 2
South = 4
West  = 8
```

A bit value of `1` means the wall is closed.  
A bit value of `0` means the wall is open.

Example:

```txt
North + South + West
1 + 4 + 8 = 13
13 = D in hexadecimal
```

When a wall is opened or closed between two neighboring cells, the corresponding opposite wall is updated as well to keep the maze representation coherent.

---

## Output File Format

The generated maze is written row by row.

Each cell is represented by exactly one hexadecimal digit.

Example:

```txt
D3951393B951555393D3
BAABAC6A8696D13AAC52
86C6C3BAC3A93AAAC3D2
...
```

After the grid, the file contains:

1. An empty line
2. Entry coordinates
3. Exit coordinates
4. The shortest path using `N`, `E`, `S`, and `W`

Example:

```txt
0,0
19,19
ESSWSSSENNEESSESS...
```

All output lines end with a newline.

---

## Visual Representation

The project renders the maze directly in the terminal using Unicode box-drawing characters and ANSI colors.

The display clearly distinguishes:

- Maze walls
- Entry cell
- Exit cell
- `42` pattern
- Normal corridor cells
- Shortest-path cells when enabled

### Interactive Menu

While the program is running, the following choices are available:

```txt
=== A-Maze-ing ===
1. Re-generate a new maze
2. Show/Hide path
3. Rotate wall colors
4. Change 42 color
5. Change path color
6. Quit
```

### Controls

| Choice | Action |
|---|---|
| `1` | Generate and display a new maze |
| `2` | Show or hide the shortest path |
| `3` | Rotate maze wall color |
| `4` | Rotate the `42` pattern color |
| `5` | Rotate the shortest-path color |
| `6` | Quit the program |

The subject requires regeneration, path show/hide, and wall-color changes. The additional `42` and path color controls are extra visual features.

---

## Reusable Maze Generator

The maze-generation logic is implemented in a standalone class:

```txt
mazegen/maze_generator.py
```

The package exposes `MazeGenerator`, allowing the generator to be imported and reused by another Python project.

### Basic Usage

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    height=15,
    width=20,
    entry=(0, 0),
    maze_exit=(19, 14),
    seed=42,
)

maze.carve_perfect_maze()

grid = maze.grid
solution = maze.solve()

print(grid)
print(solution)
```

### Custom Parameters

The constructor accepts:

- Maze height
- Maze width
- Entry coordinates
- Exit coordinates
- Optional seed

The caller can then choose the generation mode:

```python
maze.carve_perfect_maze()
```

or:

```python
maze.carve_pacman_maze()
```

### Accessing the Generated Structure

The generated maze grid is available through:

```python
maze.grid
```

Each element is the integer wall encoding of one cell.

The shortest path is available through:

```python
maze.solve()
```

To convert the coordinate path to directions:

```python
maze.path_to_directions(maze.solve())
```

---

## Building the Reusable Package

Install the standard Python build tool:

```bash
python3 -m pip install build
```

Build the package:

```bash
python3 -m build
```

The build produces files such as:

```txt
dist/
├── mazegen-1.0.0-py3-none-any.whl
└── mazegen-1.0.0.tar.gz
```

For final submission, the reusable package file required by the subject should be available at the root of the Git repository, for example:

```txt
mazegen-1.0.0-py3-none-any.whl
```

### Install the Wheel

```bash
pip install ./mazegen-1.0.0-py3-none-any.whl
```

A quick import test can then be performed with:

```bash
python3 -c "from mazegen import MazeGenerator; print('mazegen package works')"
```

---

## Project Structure

A typical final repository structure is:

```txt
.
├── a_maze_ing.py
├── config.py
├── config.txt
├── Makefile
├── README.md
├── LICENSE.md
├── pyproject.toml
├── mazegen-1.0.0-py3-none-any.whl
└── mazegen/
    ├── __init__.py
    └── maze_generator.py
```

Generated files such as `maze.txt`, `build/`, `dist/`, `*.egg-info`, `__pycache__/`, and `.mypy_cache/` may also appear during development and should be handled appropriately before final submission.

---

## Makefile Commands

| Command | Purpose |
|---|---|
| `make install` | Install the project and dependencies |
| `make run` | Run `a_maze_ing.py` with the default config |
| `make build` | Build the reusable Python package |
| `make debug` | Run with Python `pdb` |
| `make clean` | Remove cache files |
| `make lint` | Run mandatory `flake8` and `mypy` checks |
| `make lint-strict` | Run stricter type checking |

---

## Code Reusability

The main reusable component is the `MazeGenerator` class.

It provides methods for:

- Generating perfect mazes
- Generating loop-rich mazes
- Opening and closing walls coherently
- Accessing the maze grid
- Solving the maze with BFS
- Converting solutions into movement directions
- Exporting the maze
- Embedding the `42` pattern

The terminal interaction and project entry point are kept outside the reusable package logic so the generator can be imported independently in a future project.

---

## Team & Project Management

### Team Members

- oaldalgm (Omar)
- amigdadi (Ali)

### Roles

- **oaldalgm (Omar):** Implemented the core maze-generation algorithm (randomized
  DFS / recursive backtracking), the BFS shortest-path solver, and other core
  `MazeGenerator` logic — wall representation, connectivity checks, dead-end
  reduction, and loop creation.
- **amigdadi (Ali):** Implemented configuration-file parsing and validation,
  exception handling and error reporting, the `42` pattern embedding, and the
  wall/pattern/path color-rotation features.
- **Shared work:** integration, testing, debugging, and final project review.

### Initial Planning

The project was divided into several main stages:

1. Understand the maze representation and hexadecimal wall encoding
2. Parse and validate the configuration file
3. Implement maze generation
4. Implement the `42` pattern
5. Implement shortest-path solving
6. Export the maze in the required format
7. Build the interactive terminal representation
8. Handle edge cases and invalid configurations
9. Package the reusable generator
10. Run linting, testing, and final cleanup

### How the Planning Evolved

The work was not completely linear. Some parts of the generator had to be revisited after the visualizer and solver were implemented.

For example, the visual layer needed direct access to:

- Entry and exit positions
- The solved path
- Blocked `42` cells
- Wall information for each cell

This encouraged a cleaner separation between maze-generation data and terminal presentation.

### What Worked Well

- Separating generation logic into `MazeGenerator`
- Using the same wall representation for generation, solving, exporting, and rendering
- Adding an optional seed for reproducible debugging
- Using BFS for shortest-path solving
- Keeping opposite walls synchronized between neighboring cells
- Testing invalid configuration values instead of assuming valid input
- Building the generator as a reusable wheel package

### What Could Be Improved

- A dedicated automated test suite could have been created earlier
- More edge cases could be validated automatically
- The imperfect maze mode could be tested more systematically against every Pac-Man-style requirement
- Packaging and repository cleanup could have been planned earlier
- Additional maze-generation algorithms could be added in a future version

### Tools Used

- Python 3
- Git
- GitHub
- VS Code / terminal editor
- `make`
- `pip`
- `flake8`
- `mypy`
- Python `build`

---

## Error Handling

The project is designed to report invalid input with readable error messages.

Examples of invalid input include:

```txt
WIDTH=abc
```

```txt
ENTRY=100,100
```

```txt
ENTRY=5,5
EXIT=5,5
```

```txt
PERFECT=hello
```

```txt
WIDTH=20
HEIGHT=20
ENTRY=0,0
# missing EXIT
```

The main program catches errors and displays them in the form:

```txt
Error: <description>
```

---

## Testing

Useful manual tests include:

- Valid `PERFECT=True` configuration
- Valid `PERFECT=False` configuration
- Same seed generating reproducible output
- Missing configuration keys
- Duplicate configuration keys
- Non-numeric dimensions
- Zero or negative dimensions
- Entry outside the maze
- Exit outside the maze
- Entry equal to exit
- Invalid `PERFECT` value
- Small maze dimensions
- Output row width matching `WIDTH`
- Number of grid rows matching `HEIGHT`
- Wall consistency between neighboring cells
- Shortest path beginning at `ENTRY` and ending at `EXIT`
- Regeneration from the interactive menu
- Path visibility toggle
- Color rotation

---

## LICENSE

Because the maze generator is intended to be reused in a future project, a `LICENSE.md` file must be included at the root of the repository.

The chosen license must explicitly allow reuse and redistribution of the maze-generator package.

---

## Resources

### Python

- Python documentation: https://docs.python.org/3/
- `random`: https://docs.python.org/3/library/random.html
- `collections.deque`: https://docs.python.org/3/library/collections.html#collections.deque
- Python packaging guide: https://packaging.python.org/en/latest/tutorials/packaging-projects/

### Algorithms

- Maze generation algorithms: https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Randomized Depth-First Search / Recursive Backtracker: https://en.wikipedia.org/wiki/Maze_generation_algorithm#Randomized_depth-first_search
- Breadth-First Search: https://en.wikipedia.org/wiki/Breadth-first_search

### Code Quality

- PEP 8: https://peps.python.org/pep-0008/
- PEP 257: https://peps.python.org/pep-0257/
- flake8: https://flake8.pycqa.org/
- mypy: https://mypy.readthedocs.io/

---

## Use of AI

AI tools were used as a learning and review aid during the project.

Examples of AI-assisted tasks included:

- Clarifying DFS / Recursive Backtracking
- Clarifying BFS and shortest-path reconstruction
- Understanding hexadecimal and bitwise wall encoding
- Reviewing edge cases for configuration validation
- Reviewing project structure and packaging requirements
- Suggesting test cases
- Helping identify bugs during debugging
- Reviewing documentation structure

All AI-assisted suggestions should be reviewed, tested, understood, and adapted by the team before being included in the final project.

---

## Conclusion

A-Maze-ing combines several core software-engineering and computer-science concepts in one project:

- Graph traversal
- Randomized algorithms
- Backtracking
- BFS shortest-path search
- Bitwise data representation
- File parsing and validation
- Terminal rendering
- Error handling
- Static type checking
- Reusable package design
- Git-based collaboration

The final result is not only a maze application, but also a reusable `mazegen` component that can be installed and integrated into future Python projects.
