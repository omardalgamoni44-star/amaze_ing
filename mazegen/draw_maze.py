import pygame


CELL_SIZE = 40


def draw_maze(screen, maze, visited=None, stack=None):

    screen.fill((0, 0, 0))

    for y in range(maze.height):

        for x in range(maze.width):

            px = x * CELL_SIZE
            py = y * CELL_SIZE


            if visited and (x, y) in visited:
                pygame.draw.rect(
                    screen,
                    (80, 80, 80),
                    (
                        px + 3,
                        py + 3,
                        CELL_SIZE - 6,
                        CELL_SIZE - 6
                    )
                )


            if stack and (x, y) in stack:
                pygame.draw.rect(
                    screen,
                    (0, 80, 150),
                    (
                        px + 5,
                        py + 5,
                        CELL_SIZE - 10,
                        CELL_SIZE - 10
                    )
                )


            if maze.has_wall(x, y, "N"):
                pygame.draw.line(
                    screen,
                    (255, 255, 255),
                    (px, py),
                    (px + CELL_SIZE, py),
                    2
                )


            if maze.has_wall(x, y, "S"):
                pygame.draw.line(
                    screen,
                    (255, 255, 255),
                    (px, py + CELL_SIZE),
                    (px + CELL_SIZE, py + CELL_SIZE),
                    2
                )


            if maze.has_wall(x, y, "W"):
                pygame.draw.line(
                    screen,
                    (255, 255, 255),
                    (px, py),
                    (px, py + CELL_SIZE),
                    2
                )


            if maze.has_wall(x, y, "E"):
                pygame.draw.line(
                    screen,
                    (255, 255, 255),
                    (px + CELL_SIZE, py),
                    (px + CELL_SIZE, py + CELL_SIZE),
                    2
                )


            if (x, y) == maze.entry:
                pygame.draw.rect(
                    screen,
                    (0, 255, 0),
                    (
                        px + 10,
                        py + 10,
                        20,
                        20
                    )
                )


            if (x, y) == maze.maze_exit:
                pygame.draw.rect(
                    screen,
                    (255, 0, 0),
                    (
                        px + 10,
                        py + 10,
                        20,
                        20
                    )
                )


    if stack:

        x, y = stack[-1]

        pygame.draw.rect(
            screen,
            (0, 200, 255),
            (
                x * CELL_SIZE + 10,
                y * CELL_SIZE + 10,
                20,
                20
            )
        )


    pygame.display.update()