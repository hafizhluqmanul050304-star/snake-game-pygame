import random
import sys
import pygame

pygame.init()

WIDTH, HEIGHT = 900, 620
GRID_SIZE = 30
HUD_HEIGHT = 80
COLS = WIDTH // GRID_SIZE
ROWS = (HEIGHT - HUD_HEIGHT) // GRID_SIZE

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - Pygame OOP Project")
CLOCK = pygame.time.Clock()

BG_TOP = (32, 34, 48)
BG_BOTTOM = (20, 22, 32)
GRID_A = (44, 48, 66)
GRID_B = (38, 42, 58)
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
GREEN = (90, 210, 120)
GREEN_DARK = (45, 140, 80)
RED = (225, 95, 95)
GOLD = (245, 195, 75)
BLUE = (95, 145, 255)
PANEL = (255, 255, 255)
PANEL_BORDER = (195, 205, 225)

FONT = pygame.font.SysFont("arial", 24)
SMALL_FONT = pygame.font.SysFont("arial", 18)
BIG_FONT = pygame.font.SysFont("arial", 54, bold=True)
MID_FONT = pygame.font.SysFont("arial", 32, bold=True)


def draw_text(surface, text, font, color, x, y, center=False):
    label = font.render(text, True, color)
    rect = label.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(label, rect)


def draw_panel(surface, rect, color, border_color):
    shadow = pygame.Surface((rect.width + 10, rect.height + 10), pygame.SRCALPHA)
    pygame.draw.rect(
        shadow,
        (0, 0, 0, 70),
        (6, 6, rect.width, rect.height),
        border_radius=18,
    )
    surface.blit(shadow, (rect.x - 3, rect.y - 3))
    pygame.draw.rect(surface, color, rect, border_radius=18)
    pygame.draw.rect(surface, border_color, rect, 2, border_radius=18)


def draw_vertical_gradient(surface, top_color, bottom_color):
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def grid_to_pixel(cell):
    x, y = cell
    return x * GRID_SIZE, HUD_HEIGHT + y * GRID_SIZE


def draw_snake_segment(surface, cell, fill, border, is_head=False, direction=(1, 0)):
    px, py = grid_to_pixel(cell)
    center = (px + GRID_SIZE // 2, py + GRID_SIZE // 2)
    radius = GRID_SIZE // 2 - 4

    pygame.draw.circle(surface, fill, center, radius)
    pygame.draw.circle(surface, border, center, radius, 2)

    if is_head:
        eye_offset = 5

        if direction == (1, 0):
            eyes = [(-2, -eye_offset), (-2, eye_offset)]
            tongue_start = (center[0] + radius - 2, center[1])
            tongue_end = (center[0] + radius + 12, center[1])
        elif direction == (-1, 0):
            eyes = [(2, -eye_offset), (2, eye_offset)]
            tongue_start = (center[0] - radius + 2, center[1])
            tongue_end = (center[0] - radius - 12, center[1])
        elif direction == (0, -1):
            eyes = [(-eye_offset, 2), (eye_offset, 2)]
            tongue_start = (center[0], center[1] - radius + 2)
            tongue_end = (center[0], center[1] - radius - 12)
        else:
            eyes = [(-eye_offset, -2), (eye_offset, -2)]
            tongue_start = (center[0], center[1] + radius - 2)
            tongue_end = (center[0], center[1] + radius + 12)

        for ex, ey in eyes:
            pygame.draw.circle(surface, WHITE, (center[0] + ex, center[1] + ey), 4)
            pygame.draw.circle(surface, BLACK, (center[0] + ex, center[1] + ey), 2)

        pygame.draw.line(surface, RED, tongue_start, tongue_end, 2)

        if direction in ((1, 0), (-1, 0)):
            pygame.draw.line(surface, RED, tongue_end, (tongue_end[0], tongue_end[1] - 4), 2)
            pygame.draw.line(surface, RED, tongue_end, (tongue_end[0], tongue_end[1] + 4), 2)
        else:
            pygame.draw.line(surface, RED, tongue_end, (tongue_end[0] - 4, tongue_end[1]), 2)
            pygame.draw.line(surface, RED, tongue_end, (tongue_end[0] + 4, tongue_end[1]), 2)


class GameObject:
    def __init__(self, position, color):
        self.position = position
        self.color = color

    def draw(self, surface):
        px, py = grid_to_pixel(self.position)
        pygame.draw.rect(
            surface,
            self.color,
            (px + 4, py + 4, GRID_SIZE - 8, GRID_SIZE - 8),
            border_radius=8,
        )


class Food(GameObject):
    def __init__(self, position):
        super().__init__(position, RED)
        self.score_value = 1

    def draw(self, surface):
        px, py = grid_to_pixel(self.position)
        center = (px + GRID_SIZE // 2, py + GRID_SIZE // 2)
        pygame.draw.circle(surface, self.color, center, 10)
        pygame.draw.circle(surface, WHITE, (center[0] - 3, center[1] - 3), 3)


class BonusFood(Food):
    def __init__(self, position):
        super().__init__(position)
        self.color = GOLD
        self.score_value = 3

    def draw(self, surface):
        px, py = grid_to_pixel(self.position)
        points = [
            (px + 15, py + 5),
            (px + 19, py + 13),
            (px + 28, py + 14),
            (px + 21, py + 20),
            (px + 24, py + 29),
            (px + 15, py + 24),
            (px + 6, py + 29),
            (px + 9, py + 20),
            (px + 2, py + 14),
            (px + 11, py + 13),
        ]
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, WHITE, points, 2)


class Snake(GameObject):
    def __init__(self):
        start = (COLS // 2, ROWS // 2)
        super().__init__(start, GREEN)
        self.body = [
            start,
            (start[0] - 1, start[1]),
            (start[0] - 2, start[1]),
        ]
        self.direction = (1, 0)
        self.pending_direction = (1, 0)
        self.grow_amount = 0

    def set_direction(self, new_dir):
        dx, dy = self.direction
        ndx, ndy = new_dir
        if (dx + ndx, dy + ndy) != (0, 0):
            self.pending_direction = new_dir

    def move(self):
        self.direction = self.pending_direction
        head_x, head_y = self.body[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        self.body.insert(0, new_head)

        if self.grow_amount > 0:
            self.grow_amount -= 1
        else:
            self.body.pop()

    def grow(self, amount=1):
        self.grow_amount += amount

    def get_head(self):
        return self.body[0]

    def hits_wall(self):
        x, y = self.get_head()
        return x < 0 or x >= COLS or y < 0 or y >= ROWS

    def hits_self(self):
        return self.get_head() in self.body[1:]

    def draw(self, surface):
        for i, segment in enumerate(self.body):
            fill = GREEN if i == 0 else (120, 225, 145)
            border = GREEN_DARK
            draw_snake_segment(
                surface,
                segment,
                fill,
                border,
                is_head=(i == 0),
                direction=self.direction,
            )


class Game:
    def __init__(self):
        self.high_score = 0
        self.reset()

    def reset(self):
        self.snake = Snake()
        self.score = 0
        self.level = 1

        # Inisialisasi dulu supaya tidak error saat random_empty_cell dipanggil
        self.food = None
        self.bonus_food = None

        self.bonus_timer = 0
        self.game_over = False
        self.start_screen = True
        self.paused = False
        self.move_delay = 100
        self.last_move_time = pygame.time.get_ticks()

        self.food = self.spawn_food(Food)

    def random_empty_cell(self):
        occupied = set(self.snake.body)

        if self.food is not None:
            occupied.add(self.food.position)

        if self.bonus_food is not None:
            occupied.add(self.bonus_food.position)

        while True:
            cell = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
            if cell not in occupied:
                return cell

    def spawn_food(self, food_class):
        return food_class(self.random_empty_cell())

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if self.start_screen:
                    if event.key == pygame.K_RETURN:
                        self.start_screen = False
                elif self.game_over:
                    if event.key == pygame.K_RETURN:
                        self.reset()
                else:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.snake.set_direction((0, -1))
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.snake.set_direction((0, 1))
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.snake.set_direction((-1, 0))
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.snake.set_direction((1, 0))
                    elif event.key == pygame.K_p:
                        self.paused = not self.paused

    def update(self):
        if self.start_screen or self.game_over or self.paused:
            return

        now = pygame.time.get_ticks()
        if now - self.last_move_time < self.move_delay:
            return
        self.last_move_time = now

        self.snake.move()

        if self.snake.hits_wall() or self.snake.hits_self():
            self.game_over = True
            self.high_score = max(self.high_score, self.score)
            return

        if self.food is not None and self.snake.get_head() == self.food.position:
            self.score += self.food.score_value
            self.snake.grow(1)
            self.food = self.spawn_food(Food)

            if self.score % 5 == 0:
                self.level += 1
                self.move_delay = max(45, self.move_delay - 8)

            if self.bonus_food is None and random.random() < 0.35:
                self.bonus_food = self.spawn_food(BonusFood)
                self.bonus_timer = 60

        if self.bonus_food is not None and self.snake.get_head() == self.bonus_food.position:
            self.score += self.bonus_food.score_value
            self.snake.grow(2)
            self.bonus_food = None
            self.level += 1
            self.move_delay = max(45, self.move_delay - 5)

        if self.bonus_food is not None:
            self.bonus_timer -= 1
            if self.bonus_timer <= 0:
                self.bonus_food = None

    def draw_background(self):
        draw_vertical_gradient(SCREEN, BG_TOP, BG_BOTTOM)

        hud_rect = pygame.Rect(0, 0, WIDTH, HUD_HEIGHT)
        pygame.draw.rect(SCREEN, WHITE, hud_rect)
        pygame.draw.line(SCREEN, PANEL_BORDER, (0, HUD_HEIGHT), (WIDTH, HUD_HEIGHT), 2)

        for row in range(ROWS):
            for col in range(COLS):
                px = col * GRID_SIZE
                py = HUD_HEIGHT + row * GRID_SIZE
                color = GRID_A if (row + col) % 2 == 0 else GRID_B
                pygame.draw.rect(SCREEN, color, (px, py, GRID_SIZE, GRID_SIZE))

    def draw_hud(self):
        panel1 = pygame.Rect(15, 15, 220, 48)
        panel2 = pygame.Rect(250, 15, 160, 48)
        panel3 = pygame.Rect(425, 15, 180, 48)
        panel4 = pygame.Rect(620, 15, 250, 48)

        for panel in [panel1, panel2, panel3, panel4]:
            draw_panel(SCREEN, panel, PANEL, PANEL_BORDER)

        draw_text(SCREEN, f"Score: {self.score}", FONT, BLACK, 28, 27)
        draw_text(SCREEN, f"Level: {self.level}", FONT, BLACK, 265, 27)
        draw_text(SCREEN, f"High Score: {self.high_score}", FONT, BLACK, 440, 27)
        draw_text(SCREEN, "WASD / Arrow | P = Pause", SMALL_FONT, BLACK, 638, 31)

    def draw_start_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        SCREEN.blit(overlay, (0, 0))

        panel = pygame.Rect(WIDTH // 2 - 290, HEIGHT // 2 - 180, 580, 360)
        draw_panel(SCREEN, panel, PANEL, PANEL_BORDER)

        draw_text(SCREEN, "SNAKE GAME", BIG_FONT, BLUE, WIDTH // 2, HEIGHT // 2 - 90, center=True)
        draw_text(SCREEN, "Game ular sederhana dengan tema ular beneran.", FONT, BLACK, WIDTH // 2, HEIGHT // 2 - 20, center=True)
        draw_text(SCREEN, "Makan makanan merah untuk score.", FONT, BLACK, WIDTH // 2, HEIGHT // 2 + 20, center=True)
        draw_text(SCREEN, "Bintang emas adalah bonus food.", FONT, BLACK, WIDTH // 2, HEIGHT // 2 + 55, center=True)
        draw_text(SCREEN, "ENTER untuk mulai", MID_FONT, GREEN_DARK, WIDTH // 2, HEIGHT // 2 + 120, center=True)

    def draw_pause_screen(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 110))
        SCREEN.blit(overlay, (0, 0))
        draw_text(SCREEN, "PAUSED", BIG_FONT, WHITE, WIDTH // 2, HEIGHT // 2 - 20, center=True)
        draw_text(SCREEN, "Tekan P untuk lanjut", FONT, WHITE, WIDTH // 2, HEIGHT // 2 + 38, center=True)

    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        SCREEN.blit(overlay, (0, 0))

        panel = pygame.Rect(WIDTH // 2 - 260, HEIGHT // 2 - 135, 520, 270)
        draw_panel(SCREEN, panel, PANEL, PANEL_BORDER)

        draw_text(SCREEN, "GAME OVER", BIG_FONT, RED, WIDTH // 2, HEIGHT // 2 - 45, center=True)
        draw_text(SCREEN, f"Score akhir: {self.score}", MID_FONT, BLACK, WIDTH // 2, HEIGHT // 2 + 22, center=True)
        draw_text(SCREEN, "Tekan ENTER untuk main lagi", FONT, BLACK, WIDTH // 2, HEIGHT // 2 + 80, center=True)

    def draw(self):
        self.draw_background()
        self.draw_hud()

        if self.food is not None:
            self.food.draw(SCREEN)

        if self.bonus_food is not None:
            self.bonus_food.draw(SCREEN)

        self.snake.draw(SCREEN)

        if self.start_screen:
            self.draw_start_screen()
        elif self.paused:
            self.draw_pause_screen()
        elif self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            CLOCK.tick(60)


if __name__ == "__main__":
    Game().run()