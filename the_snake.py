"""Модуль игры «Змейка» на библиотеке Pygame.

Модуль содержит игровые объекты, обработку пользовательского ввода
и основной игровой цикл.
"""

from random import choice

import pygame as pg

# Размеры игрового окна и сетки.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

# Цвета игровых объектов и поля.
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость игры.
SPEED = 20

pg.init()
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pg.display.set_caption('Змейка')
clock = pg.time.Clock()


class GameObject:
    """Базовый класс игрового объекта."""

    def __init__(self, body_color=None):
        """Инициализировать позицию и цвет игрового объекта."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = body_color

    def _draw_cell(self, position=None, color=None):
        """Нарисовать одну ячейку объекта на игровом поле."""
        cell_position = position if position is not None else self.position
        cell_color = color if color is not None else self.body_color
        cell_rect = pg.Rect(cell_position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, cell_color, cell_rect)
        pg.draw.rect(screen, BORDER_COLOR, cell_rect, 1)

    def draw(self):
        """Отрисовать игровой объект; метод должен быть переопределён."""
        raise NotImplementedError('Метод draw() должен быть переопределён.')


class Apple(GameObject):
    """Класс, описывающий яблоко и его положение на игровом поле."""

    def __init__(self, occupied_positions=None, body_color=APPLE_COLOR):
        """Создать яблоко и выбрать свободную клетку для его размещения."""
        super().__init__(body_color)
        self.randomize_position(occupied_positions or set())

    def randomize_position(self, occupied_positions):
        """Выбрать случайную клетку, отсутствующую среди занятых координат."""
        free_positions = [
            (column_index * GRID_SIZE, row_index * GRID_SIZE)
            for column_index in range(GRID_WIDTH)
            for row_index in range(GRID_HEIGHT)
            if (column_index * GRID_SIZE, row_index * GRID_SIZE)
            not in occupied_positions
        ]
        self.position = choice(free_positions) if free_positions else None

    def draw(self):
        """Нарисовать яблоко на игровом поле, если для него есть позиция."""
        if self.position is None:
            return
        self._draw_cell()


class Snake(GameObject):
    """Класс, описывающий змейку и управляющий её движением."""

    def __init__(self):
        """Создать змейку и установить её начальное состояние."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Вернуть змейку в исходное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice(DIRECTIONS)
        self.last = None

    def get_head_position(self):
        """Вернуть координаты головы змейки."""
        return self.positions[0]

    def update_direction(self, new_direction):
        """Обновить направление движения змейки с учётом запрета разворота."""
        if new_direction in DIRECTIONS and new_direction != (
            -self.direction[0], -self.direction[1]
        ):
            self.direction = new_direction

    def move(self):
        """Переместить змейку на одну клетку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        direction_x, direction_y = self.direction
        new_head = (
            (head_x + direction_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + direction_y * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

        self.position = new_head

    def draw(self):
        """Обновить изображение змейки, стирая хвост и рисуя новую голову."""
        if self.last is not None:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)
            self.last = None

        self._draw_cell()


def handle_keys(game_object):
    """Обработать закрытие окна и вернуть выбранное направление движения."""
    new_direction = game_object.direction

    direction_by_key = {
        (pg.K_UP, UP): UP,
        (pg.K_UP, LEFT): UP,
        (pg.K_UP, RIGHT): UP,
        (pg.K_DOWN, DOWN): DOWN,
        (pg.K_DOWN, LEFT): DOWN,
        (pg.K_DOWN, RIGHT): DOWN,
        (pg.K_LEFT, UP): LEFT,
        (pg.K_LEFT, DOWN): LEFT,
        (pg.K_LEFT, LEFT): LEFT,
        (pg.K_RIGHT, UP): RIGHT,
        (pg.K_RIGHT, DOWN): RIGHT,
        (pg.K_RIGHT, RIGHT): RIGHT,
    }

    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit('Игра завершена пользователем.')

        if event.type == pg.KEYDOWN:
            new_direction = direction_by_key.get(
                (event.key, new_direction), new_direction
            )

    return new_direction


def main():
    """Создать игровые объекты и запустить основной цикл игры."""
    snake = Snake()
    apple = Apple(set(snake.positions))
    screen.fill(BOARD_BACKGROUND_COLOR)
    apple.draw()
    snake.draw()
    pg.display.update()

    while True:
        clock.tick(SPEED)

        snake.update_direction(handle_keys(snake))
        snake.move()
        head_position = snake.get_head_position()

        if head_position == apple.position:
            snake.length += 1
            apple.randomize_position(set(snake.positions))

        if head_position in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(set(snake.positions))
            screen.fill(BOARD_BACKGROUND_COLOR)

        apple.draw()
        snake.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
