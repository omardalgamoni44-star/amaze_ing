import sys
from typing import Dict, Tuple, Optional

from mazegen.maze_generator import MazeGenerator


def read_config(filename: str) -> Dict[str, str]:

    config = {}

    with open(filename) as file:

        for line in file:

            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" not in line:
                raise ValueError(
                    f"Invalid configuration line: {line}"
                )

            key, value = line.split("=", 1)

            key = key.strip().upper()
            value = value.strip()

            if key in config:
                raise ValueError(
                    f"Duplicate configuration key: {key}"
                )

            config[key] = value

    return config


def validate_config(
    config: Dict[str, str]
) -> Tuple[int, int, Tuple[int, int], Tuple[int, int]]:

    required = [
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT"
    ]

    for key in required:

        if key not in config:
            raise ValueError(
                f"Missing configuration key: {key}"
            )

        if not config[key]:
            raise ValueError(
                f"Empty value for: {key}"
            )

    width = int(config["WIDTH"])
    height = int(config["HEIGHT"])

    if width < 2 or height < 2:
        raise ValueError(
            "WIDTH and HEIGHT must be at least 2"
        )

    if width > 100 or height > 100:
        raise ValueError(
            "Maze size too large"
        )

    if "SEED" in config:
        int(config["SEED"])

    def position(value: str, name: str) -> Tuple[int, int]:

        try:
            x, y = map(int, value.split(","))
        except ValueError as error:

            raise ValueError(
                f"{name} must be in format x,y"
                ) from error

        if not (
            0 <= x < width
            and
            0 <= y < height
        ):

            raise ValueError(
                f"{name} outside maze bounds"
            )

        return x, y

    entry = position(
        config["ENTRY"],
        "ENTRY"
    )

    exit_pos = position(
        config["EXIT"],
        "EXIT"
    )

    if entry == exit_pos:

        raise ValueError(
            "ENTRY and EXIT cannot be the same"
        )

    if config["PERFECT"].lower() not in [
        "true",
        "false"
    ]:

        raise ValueError(
            "PERFECT must be True or False"
        )

    return width, height, entry, exit_pos


def create_maze(
    width: int,
    height: int,
    entry: Tuple[int, int],
    exit_pos: Tuple[int, int],
    perfect: bool,
    seed: Optional[int]
) -> MazeGenerator:

    maze = MazeGenerator(
        height,
        width,
        entry,
        exit_pos,
        seed
    )

    if perfect:

        maze.carve_perfect_maze()

    else:

        maze.carve_pacman_maze()

    print("Loops:", maze.count_independent_loops())

    return maze
    


def main() -> None:

    if len(sys.argv) != 2:

        print(
            "Usage: python3 a_maze_ing.py config.txt"
        )

        return

    try:

        config = read_config(
            sys.argv[1]
        )

        width, height, entry, exit_pos = validate_config(
            config
        )

        seed = (
            int(config["SEED"])
            if "SEED" in config
            else None
        )

        perfect = (
            config["PERFECT"].lower()
            == "true"
        )

        output = config["OUTPUT_FILE"]

        maze = create_maze(
            width,
            height,
            entry,
            exit_pos,
            perfect,
            seed
        )

        path = maze.solve()

        maze.export_maze(output)

    except Exception as e:

        print("Error:", e)

        return

    show_path = True

    while True:

        maze.print_ascii_maze(
            path if show_path else []
        )

        print(
            """
=== A-Maze-ing ===
1. Re-generate a new maze
2. Show/Hide path
3. Rotate wall colors
4. Change 42 color
5. Change path color
6. Quit
"""
        )

        try:

            choice = input(
                "Choice (1-6): "
            )

        except KeyboardInterrupt:

            print(
                "\nError: Keyboard interrupt"
            )

            return

        except EOFError:

            print(
                "\nInput closed"
            )

            continue

        if choice == "1":

            maze = create_maze(
                width,
                height,
                entry,
                exit_pos,
                perfect,
                seed
            )

            path = maze.solve()

            maze.export_maze(output)

        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            maze.rotate_wall_color()
        elif choice == "4":
            if not maze.blocked_cells:
                print("Error: There is no 42 pattern in this maze.")
            else:
                maze.rotate_pattern_color()
        elif choice == "5":
            maze.rotate_path_color()
        elif choice == "6":
            print("Goodbye")
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":

    main()
