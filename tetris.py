import random
import sys
from typing import List, Tuple

import pygame


CELL_SIZE = 30
COLUMNS = 10
ROWS = 20
GRID_WIDTH = COLUMNS * CELL_SIZE
GRID_HEIGHT = ROWS * CELL_SIZE
SIDE_PANEL_WIDTH = 200
WINDOW_WIDTH = GRID_WIDTH + SIDE_PANEL_WIDTH
WINDOW_HEIGHT = GRID_HEIGHT
FPS = 60

BACKGROUND_COLOR = (18, 18, 18)
GRID_COLOR = (40, 40, 40)
TEXT_COLOR = (230, 230, 230)

SHAPES = {
    "I": [
        ".....",
        ".....",
        "####.",
        ".....",
        ".....",
    ],
    "J": [
        ".....",
        ".#...",
        ".###.",
        ".....",
        ".....",
    ],
    "L": [
        ".....",
        "...#.",
        ".###.",
        ".....",
        ".....",
    ],
    "O": [
        ".....",
        ".....",
        ".##..",
        ".##..",
        ".....",
    ],
    "S": [
        ".....",
        "..##.",
        ".##..",
        ".....",
        ".....",
    ],
    "T": [
        ".....",
        "..#..",
        ".###.",
        ".....",
        ".....",
    ],
    "Z": [
        ".....",
        ".##..",
        "..##.",
        ".....",
        ".....",
    ],
}

COLORS = {
    "I": (0, 230, 255),
    "J": (40, 110, 255),
    "L": (255, 165, 0),
    "O": (255, 220, 0),
    "S": (60, 220, 60),
    "T": (180, 60, 220),
    "Z": (240, 60, 60),
}


def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    # Use pygame's bundled default font to avoid platform-specific SysFont issues.
    font = pygame.font.Font(None, size)
    font.set_bold(bold)
    return font


class Piece:
    def __init__(self, x: int, y: int, shape_key: str):
        self.x = x
        self.y = y
        self.shape_key = shape_key
        self.rotation = 0

    def image(self) -> List[str]:
        rotations = self._all_rotations(SHAPES[self.shape_key])
        return rotations[self.rotation % len(rotations)]

    def positions(self) -> List[Tuple[int, int]]:
        positions = []
        image = self.image()
        for i, row in enumerate(image):
            for j, ch in enumerate(row):
                if ch == "#":
                    positions.append((self.x + j - 2, self.y + i - 2))
        return positions

    @staticmethod
    def _rotate_once(shape: List[str]) -> List[str]:
        return ["".join(row) for row in zip(*shape[::-1])]

    @classmethod
    def _all_rotations(cls, base: List[str]) -> List[List[str]]:
        rotations = [base]
        for _ in range(3):
            rotations.append(cls._rotate_once(rotations[-1]))

        unique = []
        seen = set()
        for shape in rotations:
            key = tuple(shape)
            if key not in seen:
                seen.add(key)
                unique.append(shape)
        return unique


def create_grid(locked: dict) -> List[List[Tuple[int, int, int]]]:
    grid = [[BACKGROUND_COLOR for _ in range(COLUMNS)] for _ in range(ROWS)]
    for (x, y), color in locked.items():
        if 0 <= y < ROWS and 0 <= x < COLUMNS:
            grid[y][x] = color
    return grid


def valid_space(piece: Piece, grid: List[List[Tuple[int, int, int]]]) -> bool:
    accepted = {(x, y) for y in range(ROWS) for x in range(COLUMNS) if grid[y][x] == BACKGROUND_COLOR}
    for pos in piece.positions():
        x, y = pos
        if y < 0:
            continue
        if (x, y) not in accepted:
            return False
    return True


def check_lost(locked: dict) -> bool:
    return any(y < 1 for (_, y) in locked.keys())


def get_shape() -> Piece:
    key = random.choice(list(SHAPES.keys()))
    return Piece(COLUMNS // 2, 0, key)


def clear_rows(grid: List[List[Tuple[int, int, int]]], locked: dict) -> int:
    rows_to_clear = []
    for i in range(ROWS - 1, -1, -1):
        if BACKGROUND_COLOR not in grid[i]:
            rows_to_clear.append(i)

    if not rows_to_clear:
        return 0

    for row in rows_to_clear:
        for x in range(COLUMNS):
            locked.pop((x, row), None)

    rows_to_clear_set = set(rows_to_clear)
    shift = 0
    for y in range(ROWS - 1, -1, -1):
        if y in rows_to_clear_set:
            shift += 1
        elif shift > 0:
            for x in range(COLUMNS):
                if (x, y) in locked:
                    locked[(x, y + shift)] = locked.pop((x, y))

    return len(rows_to_clear)


def draw_grid_lines(surface: pygame.Surface) -> None:
    for y in range(ROWS + 1):
        pygame.draw.line(surface, GRID_COLOR, (0, y * CELL_SIZE), (GRID_WIDTH, y * CELL_SIZE))
    for x in range(COLUMNS + 1):
        pygame.draw.line(surface, GRID_COLOR, (x * CELL_SIZE, 0), (x * CELL_SIZE, GRID_HEIGHT))


def draw_window(
    surface: pygame.Surface,
    grid: List[List[Tuple[int, int, int]]],
    score: int,
    level: int,
    fall_speed: float,
) -> None:
    surface.fill(BACKGROUND_COLOR)
    for y in range(ROWS):
        for x in range(COLUMNS):
            color = grid[y][x]
            pygame.draw.rect(
                surface,
                color,
                (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE),
            )

    draw_grid_lines(surface)
    pygame.draw.rect(surface, (90, 90, 90), (0, 0, GRID_WIDTH, GRID_HEIGHT), 2)

    panel_rect = pygame.Rect(GRID_WIDTH, 0, SIDE_PANEL_WIDTH, WINDOW_HEIGHT)
    pygame.draw.rect(surface, (25, 25, 25), panel_rect)

    font = get_font(24, bold=True)
    small_font = get_font(20)
    title = font.render("TETRIS", True, TEXT_COLOR)
    score_text = small_font.render(f"Score: {score}", True, TEXT_COLOR)
    level_text = small_font.render(f"Level: {level}", True, TEXT_COLOR)
    speed_text = small_font.render(f"Speed: {fall_speed:.2f}", True, TEXT_COLOR)
    controls_1 = small_font.render("A/D: Move", True, TEXT_COLOR)
    controls_2 = small_font.render("W: Rotate", True, TEXT_COLOR)
    controls_3 = small_font.render("S: Soft drop", True, TEXT_COLOR)
    controls_4 = small_font.render("Space: Hard drop", True, TEXT_COLOR)
    controls_5 = small_font.render("P: Pause", True, TEXT_COLOR)

    surface.blit(title, (GRID_WIDTH + 30, 30))
    surface.blit(score_text, (GRID_WIDTH + 20, 110))
    surface.blit(level_text, (GRID_WIDTH + 20, 145))
    surface.blit(speed_text, (GRID_WIDTH + 20, 180))
    surface.blit(controls_1, (GRID_WIDTH + 20, 260))
    surface.blit(controls_2, (GRID_WIDTH + 20, 290))
    surface.blit(controls_3, (GRID_WIDTH + 20, 320))
    surface.blit(controls_4, (GRID_WIDTH + 20, 350))
    surface.blit(controls_5, (GRID_WIDTH + 20, 380))


def draw_next_piece(surface: pygame.Surface, piece: Piece) -> None:
    font = get_font(20, bold=True)
    label = font.render("Next:", True, TEXT_COLOR)
    surface.blit(label, (GRID_WIDTH + 20, 430))
    image = piece.image()
    for i, row in enumerate(image):
        for j, ch in enumerate(row):
            if ch == "#":
                pygame.draw.rect(
                    surface,
                    COLORS[piece.shape_key],
                    (GRID_WIDTH + 30 + j * 20, 470 + i * 20, 18, 18),
                )


def draw_center_text(surface: pygame.Surface, text: str, color: Tuple[int, int, int]) -> None:
    font = get_font(40, bold=True)
    text_surface = font.render(text, True, color)
    rect = text_surface.get_rect(center=(GRID_WIDTH // 2, GRID_HEIGHT // 2))
    surface.blit(text_surface, rect)


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Python Tetris")
    clock = pygame.time.Clock()

    locked_positions = {}
    current_piece = get_shape()
    next_piece = get_shape()
    fall_time = 0
    level_time = 0
    fall_speed = 0.6
    score = 0
    level = 1
    paused = False

    running = True
    while running:
        grid = create_grid(locked_positions)
        delta = clock.tick(FPS)
        if not paused:
            fall_time += delta
            level_time += delta

        if level_time / 1000 > 20:
            level_time = 0
            level += 1
            fall_speed = max(0.12, fall_speed - 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused
                if paused:
                    continue

                if event.key == pygame.K_a:
                    current_piece.x -= 1
                    if not valid_space(current_piece, grid):
                        current_piece.x += 1
                elif event.key == pygame.K_d:
                    current_piece.x += 1
                    if not valid_space(current_piece, grid):
                        current_piece.x -= 1
                elif event.key == pygame.K_w:
                    current_piece.rotation += 1
                    if not valid_space(current_piece, grid):
                        current_piece.rotation -= 1
                elif event.key == pygame.K_s:
                    current_piece.y += 1
                    if not valid_space(current_piece, grid):
                        current_piece.y -= 1
                elif event.key == pygame.K_SPACE:
                    while valid_space(current_piece, grid):
                        current_piece.y += 1
                    current_piece.y -= 1

        if not paused and fall_time / 1000 >= fall_speed:
            fall_time = 0
            current_piece.y += 1
            if not valid_space(current_piece, grid):
                current_piece.y -= 1
                for x, y in current_piece.positions():
                    if y >= 0:
                        locked_positions[(x, y)] = COLORS[current_piece.shape_key]
                current_piece = next_piece
                next_piece = get_shape()

                cleared = clear_rows(grid, locked_positions)
                if cleared == 1:
                    score += 100
                elif cleared == 2:
                    score += 250
                elif cleared == 3:
                    score += 450
                elif cleared >= 4:
                    score += 700

        for x, y in current_piece.positions():
            if y >= 0:
                grid[y][x] = COLORS[current_piece.shape_key]

        draw_window(screen, grid, score, level, fall_speed)
        draw_next_piece(screen, next_piece)

        if paused:
            draw_center_text(screen, "PAUSED", (255, 200, 0))

        pygame.display.update()

        if check_lost(locked_positions):
            draw_center_text(screen, "GAME OVER", (255, 70, 70))
            pygame.display.update()
            pygame.time.delay(1800)
            running = False

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
