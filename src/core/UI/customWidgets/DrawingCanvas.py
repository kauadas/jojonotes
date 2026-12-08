from PySide6.QtWidgets import (QWidget, QColorDialog, QToolBar, QSpinBox)
from PySide6.QtGui import (QMouseEvent, QPaintEvent, 
                           QPainter, QColor, QPixmap,
                           QPen, QAction)
from PySide6.QtCore import QPoint, Qt, QRect
from core.UI.customWidgets.DrawingTools import Pen, Erase, RectTool

def is_inside(p1, p2, x0, y0, x1, y1):
    rect = QRect(x0, y0, x1-x0, y1-y0)
    return rect.intersects(QRect(p1, p2).normalized())

class CanvasToolBar(QToolBar):
    def __init__(self, canvas):
        super().__init__(canvas)
        
        self.canvas = canvas
        self.set_color = QAction("set pen color", self)
        self.icon = QPixmap(100,100)
        self.icon.fill(self.canvas.pen_color)
        self.set_color.setIcon(self.icon)
        self.set_color.triggered.connect(self.OnColorAction)
        self.addAction(self.set_color)

        self.pen = QAction("Pen", self)
        self.pen.triggered.connect(lambda : self.canvas.setTool("pen"))
        self.addAction(self.pen)

        self.erase = QAction("erase", self)
        self.erase.triggered.connect(lambda : self.canvas.setTool("erase"))
        self.addAction(self.erase)

        self.rect_ = QAction("rect", self)
        self.rect_.triggered.connect(lambda : self.canvas.setTool("rect"))
        self.addAction(self.rect_)

        self.save = QAction("Save", self)
        self.save.triggered.connect(self.canvas.save)
        self.addAction(self.save)

        PenSize = QSpinBox(self, value=self.canvas.pen_width, minimum=0, maximum=200)
        PenSize.valueChanged.connect(self.set_pen_size)
        self.addWidget(PenSize)

    def OnColorAction(self):
        color = QColorDialog.getColor(self.canvas.pen_color)
        if color:
            self.canvas.pen_color = color
            self.icon.fill(color)
            self.set_color.setIcon(self.icon)
            self.canvas.updateCursor()

    def set_pen_size(self, _):
        self.canvas.pen_width = _
        self.canvas.updateCursor()

class DrawingCanvas(QWidget):
    def __init__(self):
        super().__init__()
        self.objects = []
        self.last_point = QPoint()
        self.tools = {"pen": Pen(self),
                      "erase": Erase(self),
                      "rect": RectTool(self)
                      }
        self.tool = self.tools["pen"]

        self.pen_color = QColor("#000000")
        self.pen_width = 5
        self.offset = QPoint()
        self.updateCursor()

    def setTool(self, tool):
        if tool in self.tools:
            self.tool = self.tools[tool]
        self.updateCursor()

    def updateCursor(self):
        self.cursor_ = QPixmap(self.pen_width, self.pen_width)
        with QPainter(self.cursor_) as painter:
            if self.tool != self.tools["erase"] :
                painter.setBrush(self.pen_color)
            else:
                painter.setPen(Qt.red)
            painter.drawEllipse(QPoint(int(self.pen_width/2), int(self.pen_width / 2)), int(self.pen_width/2), int(self.pen_width/2))


        self.setCursor(self.cursor_)

    def paintEvent(self, event: QPaintEvent) -> None:
        with QPainter(self) as painter:
            painter.fillRect(self.rect(), QColor("#FFFFFF"))
            self.paint(painter)


        return super().paintEvent(event)


    def paint(self, painter: QPainter, offset=None, render_outside=False):
        offset = offset or self.offset
        
        window_width, height = self.size().toTuple()
        for obj in self.objects:
            pen = QPen(obj.color, obj.width, Qt.PenStyle.SolidLine)
            painter.setPen(pen)
            obj.draw(painter, offset)
        
        
    def mousePressEvent(self, event: QMouseEvent) -> None:
        self.last_point = event.position().toPoint()
        if event.buttons() & Qt.MouseButton.LeftButton and self.tool:
            self.tool.on_mouse_press(self.last_point - self.offset)

        return super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() & Qt.MouseButton.LeftButton:
            current_point = event.position().toPoint()
            if self.tool:
                self.tool.on_mouse_move(current_point - self.offset)
                self.update()

        elif event.buttons() & Qt.MouseButton.RightButton:
            current_point = event.position().toPoint()
            delta = current_point - self.last_point
            self.last_point = current_point
            self.offset += delta
            self.update()

        return super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        current_point = event.position().toPoint()
        if event.buttons() & Qt.MouseButton.LeftButton and self.tool:
            self.tool.on_mouse_release(current_point - self.offset)
            
        self.update()

        return super().mouseReleaseEvent(event)

    def save(self, path):
        if not self.objects: return
        
            
if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication, QVBoxLayout

    app = QApplication([])
    teste = QWidget()
    layout = QVBoxLayout(teste)
    canva = DrawingCanvas()
    toolBar = CanvasToolBar(canva)
    layout.addWidget(toolBar)
    layout.addWidget(canva)
    
    teste.show()

    app.exec()