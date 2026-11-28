from dataclasses import dataclass
from abc import ABC, abstractmethod
from PySide6.QtCore import QPoint, Qt, QRect
from PySide6.QtGui import QColor

@dataclass
class Stroke(ABC):
    start: QPoint
    end: QPoint
    color: QColor
    width: int

    @abstractmethod
    def draw(self, painter, offset):
        pass

class Line(Stroke):
    def draw(self, painter, offset):
        painter.drawLine(self.start+offset, self.end+offset)

class Tool(ABC):
    def __init__(self):
        self.last_point = QPoint()

    def on_mouse_press(self, event):
        pass

    def on_mouse_move(self, event):
        pass

    def on_mouse_release(self, event):
        pass

class Pen(Tool):
    def on_mouse_press(self, event):
        self.last_point = event.position().toPoint()

    def on_mouse_move(self, event, color, width):
        current_point = event.position().toPoint()
        line = Line(self.last_point, current_point, color, width)
        self.last_point = current_point
        return line
        