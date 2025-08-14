import pygame
import sys
import random
import pickle
import os

pygame.init()

# --- 常量设置 ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
GREEN = (0, 200, 0)
BLUE = (30, 144, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 100, 0)

WIDTH, HEIGHT = 1200, 800
GRID_SIZE = 20
STATUS_BAR_HEIGHT = 60
GAME_HEIGHT = HEIGHT - STATUS_BAR_HEIGHT
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = GAME_HEIGHT // GRID_SIZE
FPS = 8
SAVE_FILE = "snake_save.pkl"

# --- 屏幕与字体 ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game with UI")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 28)
small_font = pygame.font.SysFont("Arial", 20)

# --- 游戏按钮类 ---
class Button:
    def __init__(self, text, x, y, w, h, color, hover_color, text_color, action=None, enabled=True):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.action = action
        self.enabled = enabled

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()[0]
        color = self.color if not self.enabled else (self.hover_color if self.rect.collidepoint(mouse_pos) else self.color)
        pygame.draw.rect(surface, color, self.rect)
        text = small_font.render(self.text, True, self.text_color)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)
        if self.enabled and mouse_click and self.rect.collidepoint(mouse_pos):
            pygame.time.delay(150)
            if self.action:
                return self.action()

# --- 游戏实体类 ---
class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = random.choice([(0, -1), (0, 1), (1, 0), (-1, 0)])
        self.next_direction = self.direction
        self.grow_pending = 0
        self.score = 0

    def change_direction(self, d):
        if (d[0] * -1, d[1] * -1) != self.direction:
            self.next_direction = d

    def move(self):
        self.direction = self.next_direction
        x, y = self.positions[0]
        dx, dy = self.direction
        new = ((x + dx) % GRID_WIDTH, (y + dy) % GRID_HEIGHT)
        if new in self.positions:
            return False
        self.positions.insert(0, new)
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.positions.pop()
        return True

    def grow(self):
        self.grow_pending += 1
        self.score += 1

    def draw(self, surface):
        for i, (x, y) in enumerate(self.positions):
            color = GREEN if i == 0 else DARK_GREEN
            pygame.draw.rect(surface, color, (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE))

class Food:
    def __init__(self, snake_positions):
        self.position = self.randomize(snake_positions)

    def randomize(self, snake_positions):
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in snake_positions:
                return pos

    def draw(self, surface):
        x, y = self.position
        pygame.draw.rect(surface, RED, (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE))

# --- 游戏逻辑 ---
class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake.positions)
        self.status = ""
        self.paused = False
        self.over = False

        # 状态栏按钮
        self.buttons = [
            Button("Pause", 10, HEIGHT - 50, 100, 40, BLUE, YELLOW, WHITE, self.toggle_pause),
            Button("Save", 120, HEIGHT - 50, 100, 40, BLUE, YELLOW, WHITE, self.save_game),
            Button("Exit", 230, HEIGHT - 50, 100, 40, RED, YELLOW, WHITE, self.exit_to_menu)
        ]

    def toggle_pause(self):
        self.paused = not self.paused
        self.status = "Paused" if self.paused else ""

    def save_game(self):
        state = {
            "snake": self.snake.positions,
            "dir": self.snake.direction,
            "next_dir": self.snake.next_direction,
            "score": self.snake.score,
            "food": self.food.position
        }
        with open(SAVE_FILE, "wb") as f:
            pickle.dump(state, f)
        self.status = "Game Saved"

    def load_game(self):
        try:
            with open(SAVE_FILE, "rb") as f:
                data = pickle.load(f)
                self.snake.positions = data["snake"]
                self.snake.direction = data["dir"]
                self.snake.next_direction = data["next_dir"]
                self.snake.score = data["score"]
                self.food.position = data["food"]
                self.status = "Game Loaded"
        except:
            self.status = "No Save Found"

    def exit_to_menu(self):
        return "MENU"

    def reset(self):
        self.snake.reset()
        self.food = Food(self.snake.positions)
        self.status = ""
        self.paused = False
        self.over = False

    def update(self):
        if not self.paused and not self.over:
            if not self.snake.move():
                self.status = "Game Over"
                self.over = True
            elif self.snake.positions[0] == self.food.position:
                self.snake.grow()
                self.food = Food(self.snake.positions)

    def draw(self, surface):
        surface.fill(BLACK)
        self.snake.draw(surface)
        self.food.draw(surface)

        # 底部状态栏
        pygame.draw.rect(surface, (30, 30, 30), (0, GAME_HEIGHT, WIDTH, STATUS_BAR_HEIGHT))
        for btn in self.buttons:
            btn.draw(surface)

        score_text = small_font.render(f"Score: {self.snake.score}", True, WHITE)
        surface.blit(score_text, (400, HEIGHT - 45))

        if self.status:
            status_text = small_font.render(self.status, True, YELLOW)
            surface.blit(status_text, (580, HEIGHT - 45))

# --- 主菜单 ---
def main_menu():
    new_btn = Button("New Game", WIDTH // 2 - 100, 200, 200, 50, GREEN, YELLOW, WHITE, lambda: "NEW")
    cont_btn = Button("Continue", WIDTH // 2 - 100, 280, 200, 50, BLUE, YELLOW, WHITE, lambda: "CONTINUE", os.path.exists(SAVE_FILE))
    quit_btn = Button("Quit", WIDTH // 2 - 100, 360, 200, 50, GRAY, GRAY, WHITE, lambda: "QUIT")

    while True:
        screen.fill(BLACK)
        title = font.render("SNAKE GAME", True, GREEN)
        screen.blit(title, (WIDTH // 2 - 100, 100))
        for btn in [new_btn, cont_btn, quit_btn]:
            result = btn.draw(screen)
            if result:
                return result
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
        pygame.display.flip()
        clock.tick(30)

# --- 主游戏循环 ---
def main():
    game = Game()
    state = "MENU"

    while True:
        if state == "MENU":
            sel = main_menu()
            if sel == "NEW":
                game.reset()
                state = "PLAYING"
            elif sel == "CONTINUE":
                game.load_game()
                state = "PLAYING"
            elif sel == "QUIT":
                pygame.quit(); sys.exit()

        while state == "PLAYING":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        game.snake.change_direction((0, -1))
                    elif event.key == pygame.K_DOWN:
                        game.snake.change_direction((0, 1))
                    elif event.key == pygame.K_LEFT:
                        game.snake.change_direction((-1, 0))
                    elif event.key == pygame.K_RIGHT:
                        game.snake.change_direction((1, 0))

            result = game.update()
            game.draw(screen)
            for btn in game.buttons:
                res = btn.draw(screen)
                if res == "MENU":
                    state = "MENU"
                    break

            pygame.display.flip()
            clock.tick(FPS)

if __name__ == "__main__":
    main()
