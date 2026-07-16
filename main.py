import random
import tkinter as tk
from dataclasses import dataclass


CELL_SIZE = 24
GRID_WIDTH = 24
GRID_HEIGHT = 20
START_SPEED_MS = 130
MIN_SPEED_MS = 60
SPEED_STEP = 3

BG_COLOR = "#101820"
GRID_COLOR = "#172532"
SNAKE_HEAD = "#5ee06f"
SNAKE_BODY = "#2fbf5b"
FOOD_COLOR = "#ff5252"
TEXT_COLOR = "#f3f7fb"
MUTED_TEXT = "#9fb0c0"


@dataclass(frozen=True)
class Point:
    x: int
    y: int


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("贪吃蛇")
        self.root.resizable(False, False)

        self.canvas_width = CELL_SIZE * GRID_WIDTH
        self.canvas_height = CELL_SIZE * GRID_HEIGHT

        self.score_label = tk.Label(
            root,
            text="分数: 0    方向键/WASD 控制    空格暂停    R 重开",
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=("Microsoft YaHei UI", 12),
            padx=12,
            pady=10,
        )
        self.score_label.pack(fill=tk.X)

        self.canvas = tk.Canvas(
            root,
            width=self.canvas_width,
            height=self.canvas_height,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.root.bind("<KeyPress>", self.on_key_press)
        self.reset()

    def reset(self) -> None:
        center = Point(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.snake = [
            center,
            Point(center.x - 1, center.y),
            Point(center.x - 2, center.y),
        ]
        self.direction = Point(1, 0)
        self.next_direction = self.direction
        self.food = self.spawn_food()
        self.score = 0
        self.speed_ms = START_SPEED_MS
        self.paused = False
        self.game_over = False
        self.update_score()
        self.draw()
        self.root.after(self.speed_ms, self.tick)

    def spawn_food(self) -> Point:
        snake_cells = set(self.snake)
        empty_cells = [
            Point(x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if Point(x, y) not in snake_cells
        ]
        return random.choice(empty_cells)

    def on_key_press(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        directions = {
            "up": Point(0, -1),
            "w": Point(0, -1),
            "down": Point(0, 1),
            "s": Point(0, 1),
            "left": Point(-1, 0),
            "a": Point(-1, 0),
            "right": Point(1, 0),
            "d": Point(1, 0),
        }

        if key == "space":
            if not self.game_over:
                self.paused = not self.paused
                self.draw()
            return

        if key == "r":
            self.reset()
            return

        if key in directions:
            new_direction = directions[key]
            if not self.is_reverse(new_direction):
                self.next_direction = new_direction

    def is_reverse(self, new_direction: Point) -> bool:
        return (
            new_direction.x + self.direction.x == 0
            and new_direction.y + self.direction.y == 0
        )

    def tick(self) -> None:
        if self.game_over:
            return

        if not self.paused:
            self.move()
            self.draw()

        self.root.after(self.speed_ms, self.tick)

    def move(self) -> None:
        self.direction = self.next_direction
        head = self.snake[0]
        new_head = Point(head.x + self.direction.x, head.y + self.direction.y)

        if self.hit_wall(new_head) or new_head in self.snake:
            self.game_over = True
            self.draw()
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 10
            self.speed_ms = max(MIN_SPEED_MS, self.speed_ms - SPEED_STEP)
            self.food = self.spawn_food()
            self.update_score()
        else:
            self.snake.pop()

    def hit_wall(self, point: Point) -> bool:
        return (
            point.x < 0
            or point.x >= GRID_WIDTH
            or point.y < 0
            or point.y >= GRID_HEIGHT
        )

    def update_score(self) -> None:
        self.score_label.config(
            text=f"分数: {self.score}    方向键/WASD 控制    空格暂停    R 重开"
        )

    def draw(self) -> None:
        self.canvas.delete("all")
        self.draw_grid()
        self.draw_cell(self.food, FOOD_COLOR, inset=4)

        for index, cell in enumerate(reversed(self.snake)):
            color = SNAKE_HEAD if cell == self.snake[0] else SNAKE_BODY
            self.draw_cell(cell, color, inset=3 if index else 4)

        if self.paused:
            self.draw_center_message("已暂停", "按空格继续")
        elif self.game_over:
            self.draw_center_message("游戏结束", "按 R 重新开始")

    def draw_grid(self) -> None:
        for x in range(0, self.canvas_width, CELL_SIZE):
            self.canvas.create_line(x, 0, x, self.canvas_height, fill=GRID_COLOR)
        for y in range(0, self.canvas_height, CELL_SIZE):
            self.canvas.create_line(0, y, self.canvas_width, y, fill=GRID_COLOR)

    def draw_cell(self, point: Point, color: str, inset: int = 2) -> None:
        x1 = point.x * CELL_SIZE + inset
        y1 = point.y * CELL_SIZE + inset
        x2 = (point.x + 1) * CELL_SIZE - inset
        y2 = (point.y + 1) * CELL_SIZE - inset
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

    def draw_center_message(self, title: str, subtitle: str) -> None:
        cx = self.canvas_width // 2
        cy = self.canvas_height // 2
        self.canvas.create_rectangle(
            cx - 150,
            cy - 58,
            cx + 150,
            cy + 58,
            fill="#0b1218",
            outline="#2e465c",
            width=2,
        )
        self.canvas.create_text(
            cx,
            cy - 14,
            text=title,
            fill=TEXT_COLOR,
            font=("Microsoft YaHei UI", 24, "bold"),
        )
        self.canvas.create_text(
            cx,
            cy + 24,
            text=subtitle,
            fill=MUTED_TEXT,
            font=("Microsoft YaHei UI", 12),
        )


def main() -> None:
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
