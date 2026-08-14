import pygame
import time

from mazegen.maze_generator import MazeGenerator
from mazegen.draw_maze import draw_maze, CELL_SIZE


maze = MazeGenerator(
    10,
    10,
    (0, 0),
    (9, 9)
)


pygame.init()

screen = pygame.display.set_mode(
    (
        maze.width * CELL_SIZE,
        maze.height * CELL_SIZE
    )
)

pygame.display.set_caption("A-Maze-ing")


def update_display(maze, visited, stack):

    print("visited:", len(visited), "stack:", stack[-1] if stack else None)

    draw_maze(screen, maze, visited, stack)

    time.sleep(0.5)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    draw_maze(screen, maze, visited, stack)

    time.sleep(0.5)


maze.carve_perfect_maze(update_display)


running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False


    draw_maze(screen, maze)

pygame.quit()