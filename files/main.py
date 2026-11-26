import sys
import random
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor, QPixmap
from settings import *
from save import load_data, update_record


class SnakeGame(QWidget):
    def __init__(self):
        super().__init__()

        self.board_size = 20
        self.cell_size = 22
        self.hunger_limit = 10      

        self.snake = [(5, 5), (4, 5), (3, 5)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food = None

        self.food_pixmap = QPixmap(Food_PNG).scaled(
            self.cell_size, self.cell_size,
            Qt.IgnoreAspectRatio, Qt.SmoothTransformation
        )

        self.food_counter = 0
        self.time = 0
        self.hunger = self.hunger_limit
        self.game_over = False
        self.running = False

        self.record = load_data()

        self.game_timer = QTimer(self)   
        self.clock = QTimer(self)        

        self.set_appear()
        self.initUI()
        self.connects()
        self.show()

    def set_appear(self):
        self.setWindowTitle("Snake Game")
        self.setGeometry(100, 100, 400, 400)
        self.setFocusPolicy(Qt.StrongFocus)

    def initUI(self):
        self.time_label = QLabel("Час: 0 сек")
        self.food_label = QLabel("Їжа: 0")
        self.hunger_label = QLabel("Голод: " + str(self.hunger_limit))
        self.status_label = QLabel("Натисни SPACE для старту")
        self.record_label = QLabel(self.record_text())

        for label in [self.time_label, self.food_label, self.hunger_label, self.status_label, self.record_label]:
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("font-size: 16px;")

        self.record_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #d4a017;")

        self.start_btn = QPushButton("Старт")
        self.start_btn.setFocusPolicy(Qt.NoFocus)

        
        self.board_area = QWidget()
        self.board_area.setFixedSize(self.board_size * self.cell_size, self.board_size * self.cell_size)

        info = QHBoxLayout()
        info.addWidget(self.time_label)
        info.addWidget(self.food_label)
        info.addWidget(self.hunger_label)

        layout = QVBoxLayout()
        layout.addLayout(info)
        layout.addWidget(self.status_label)
        layout.addWidget(self.record_label)
        layout.addWidget(self.board_area, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.start_btn)
        self.setLayout(layout)

    def record_text(self):
        return "Кращий результат: їжа " + str(self.record["best_food"]) + ", час " + str(self.record["best_time"]) + " сек"

    def connects(self):
        self.start_btn.clicked.connect(self.start_game)
        self.game_timer.timeout.connect(self.move_snake)
        self.clock.timeout.connect(self.update_timer)

    def spawn_food(self):
        while True:
            position = (random.randint(0, self.board_size - 1), random.randint(0, self.board_size - 1))
            if position not in self.snake:
                return position

    def start_game(self):
        self.snake = [(5, 5), (4, 5), (3, 5)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food = self.spawn_food()

        self.food_counter = 0
        self.time = 0
        self.hunger = self.hunger_limit
        self.game_over = False
        self.running = True

        self.time_label.setText("Час: 0 сек")
        self.food_label.setText("Їжа: 0")
        self.hunger_label.setText("Голод: " + str(self.hunger))
        self.status_label.setText("Гра триває")

        self.game_timer.start(150)
        self.clock.start(1000)
        self.setFocus()
        self.update()

    def move_snake(self):
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])

        eating = new_head == self.food
        body = self.snake if eating else self.snake[:-1]

        
        if not (0 <= new_head[0] < self.board_size and 0 <= new_head[1] < self.board_size) or new_head in body:
            self.end_game("Змія врізалась")
            return

        self.snake.insert(0, new_head)

        if eating:
            self.food_counter += 1
            self.hunger = self.hunger_limit
            self.food = self.spawn_food()
            self.food_label.setText("Їжа: " + str(self.food_counter))
            self.hunger_label.setText("Голод: " + str(self.hunger))
        else:
            self.snake.pop()

        self.update()

    def update_timer(self):
        self.time += 1
        self.hunger -= 1
        self.time_label.setText("Час: " + str(self.time) + " сек")
        self.hunger_label.setText("Голод: " + str(self.hunger))

        if self.hunger <= 0:
            self.end_game("Змія померла з голоду")

    def end_game(self, reason):
        self.game_over = True
        self.running = False
        self.game_timer.stop()
        self.clock.stop()
        self.record = update_record(self.food_counter, self.time)
        self.record_label.setText(self.record_text())
        self.status_label.setText(reason + "! Час: " + str(self.time) + " сек, їжі: " + str(self.food_counter) + ". SPACE - заново")
        self.update()

    def keyPressEvent(self, event):
        key = event.key()

        if key == Qt.Key_Space and not self.running:
            self.start_game()
            return

        if not self.running:
            return

        
        if key in (Qt.Key_Up, Qt.Key_W) and self.direction != (0, 1):
            self.next_direction = (0, -1)
        elif key in (Qt.Key_Down, Qt.Key_S) and self.direction != (0, -1):
            self.next_direction = (0, 1)
        elif key in (Qt.Key_Left, Qt.Key_A) and self.direction != (1, 0):
            self.next_direction = (-1, 0)
        elif key in (Qt.Key_Right, Qt.Key_D) and self.direction != (-1, 0):
            self.next_direction = (1, 0)

    def paintEvent(self, event):
        painter = QPainter(self)
        origin = self.board_area.geometry().topLeft()
        size = self.board_size * self.cell_size

        painter.setBrush(QColor(30, 30, 30))
        painter.drawRect(origin.x(), origin.y(), size, size)

        if self.food is not None:
            fx = origin.x() + self.food[0] * self.cell_size
            fy = origin.y() + self.food[1] * self.cell_size
            if not self.food_pixmap.isNull():
                painter.drawPixmap(fx, fy, self.food_pixmap)
            else:
                painter.setBrush(QColor(220, 50, 50))
                painter.drawRect(fx, fy, self.cell_size, self.cell_size)

        for i, (x, y) in enumerate(self.snake):
            painter.setBrush(QColor(80, 220, 80) if i == 0 else QColor(40, 160, 40))
            painter.drawRect(origin.x() + x * self.cell_size,
                             origin.y() + y * self.cell_size,
                             self.cell_size, self.cell_size)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    game = SnakeGame()
    sys.exit(app.exec_())