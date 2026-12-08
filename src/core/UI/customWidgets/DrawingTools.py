from dataclasses import dataclass
from abc import ABC, abstractmethod
from PySide6.QtCore import QPoint, QRect
from PySide6.QtGui import (QColor, QPainterPath, QPainterPathStroker)



@dataclass
class Stroke(ABC):
    start: QPoint
    end: QPoint
    color: QColor
    width: int

    @abstractmethod
    def draw(self, painter, offset):
        pass

    @abstractmethod
    def intersects(self, path):
        pass

class PenLine(Stroke):
    def draw(self, painter, offset):
        painter.drawLine(self.start+offset, self.end+offset)

    def intersects(self, obj_path):
        
        path = QPainterPath()
        path.moveTo(self.start)
        path.lineTo(self.end)

        stroker = QPainterPathStroker()
        stroker.setWidth(self.width)
        x = stroker.createStroke(path).intersects(obj_path)
        return x


class Rect(Stroke):
    def draw(self, painter, offset):
        pos = self.start+offset
        end = self.end+offset
        rect = QRect(pos, end)
        painter.drawRect(rect)

    def intersects(self, obj_path):
        path = QPainterPath()
        size = self.end - self.start
        pos = self.start
        rect = QRect(self.start, self.end).normalized()
        path.addRect(rect)

        stroker = QPainterPathStroker()
        stroker.setWidth(self.width)
        x = stroker.createStroke(path).intersects(obj_path)
        return x

class Tool(ABC):
    def __init__(self, canvas):
        self.canvas = canvas
        self.last_point = None

    def on_mouse_press(self, *args):
        pass

    def on_mouse_move(self, *args):
        pass

    def on_mouse_release(self, *args):
        pass

class Pen(Tool):
    def on_mouse_press(self, pos):
        self.last_point = pos

    def on_mouse_move(self, current_point):
        line = PenLine(self.last_point, current_point, self.canvas.pen_color, self.canvas.pen_width)
        self.last_point = current_point
        self.canvas.objects.append(line)

class RectTool(Tool):
    def __init__(self, canvas):
        super().__init__(canvas)
        self.temp_rect = None

    def on_mouse_press(self, pos):
        self.last_point = pos
        self.temp_rect = None

    def on_mouse_release(self, current_point):
        if self.last_point: return
        if self.temp_rect:
            self.canvas.objects.remove(self.temp_rect)
            self.temp_rect = None
        
        obj = Rect(self.last_point, current_point, self.canvas.pen_color, self.canvas.pen_width)
        self.last_point = None
        self.canvas.objects.append(obj)

    def on_mouse_move(self, current_point):
        if self.last_point is None: return

        obj = Rect(self.last_point, current_point, self.canvas.pen_color, self.canvas.pen_width)
        if self.temp_rect:
            print("removing", self.canvas.pen_color)
            self.canvas.objects.remove(self.temp_rect)

        self.temp_rect = obj
        self.canvas.objects.append(obj)
        

class Erase(Tool):
    def on_mouse_move(self, current_point):
        area = QPainterPath()
        area.addEllipse(current_point, self.canvas.pen_width, self.canvas.pen_width)

        self.canvas.objects = [stroke for stroke in self.canvas.objects if not stroke.intersects(area)]

