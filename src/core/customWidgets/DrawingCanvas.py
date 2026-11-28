from PySide6.QtWidgets import (QWidget, QColorDialog, QToolBar, QSpinBox)
from PySide6.QtGui import (QMouseEvent, QPaintEvent, 
                           QPainter, QColor, QPixmap,
                           QPen, QAction)
from PySide6.QtCore import QPoint, Qt, QRect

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

        self.tool = "pen"
        self.pen_color = QColor("#000000")
        self.pen_width = 5
        self.offset = QPoint()
        self.updateCursor()

    def setTool(self, tool):
        self.tool = tool
        self.updateCursor()

    def updateCursor(self):
        self.cursor_ = QPixmap(self.pen_width, self.pen_width)
        with QPainter(self.cursor_) as painter:
            if self.tool != "erase":
                painter.setBrush(self.pen_color)
            else:
                painter.setPen(Qt.red)
            painter.drawEllipse(QPoint(int(self.pen_width/2), int(self.pen_width / 2)), self.pen_width/2, self.pen_width/2)


        self.setCursor(self.cursor_)

    def paintEvent(self, event: QPaintEvent) -> None:
        with QPainter(self) as painter:
            painter.fillRect(self.rect(), QColor("#FFFFFF"))
            self.paint(painter)


        return super().paintEvent(event)


    def paint(self, painter, offset=None, render_outside=False):
        offset = offset or self.offset
        
        window_width, height = self.size().toTuple()
        print(window_width, height)
        for type, pos, color, width in self.objects:
            if (not render_outside) and (not is_inside(pos[0]+offset, pos[1]+offset, 0, 0, window_width, height)): continue
                
            painter.setPen(QPen(color, width, Qt.PenStyle.SolidLine))
            if type == "line":
                painter.drawLine(pos[0]+offset, pos[1]+offset)
        
    def mousePressEvent(self, event: QMouseEvent) -> None:
        self.last_point = event.position().toPoint()

        return super().mousePressEvent(event)

    def DrawWithPen(self, current_point):
        self.objects.append(("line", [self.last_point-self.offset, current_point-self.offset], self.pen_color, self.pen_width))
        self.last_point = current_point
        self.update()


    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() & Qt.MouseButton.LeftButton:
            current_point = event.position().toPoint()
            if self.tool == "pen":
                self.DrawWithPen(current_point)
            elif self.tool == "erase":
                self.Erase(current_point)

        elif event.buttons() & Qt.MouseButton.RightButton:
            current_point = event.position().toPoint()
            delta = current_point - self.last_point
            self.last_point = current_point
            self.offset += delta
            self.update()

        return super().mouseMoveEvent(event)

    def save(self, path):
        if not self.objects: return
        min_x = min(min(self.objects, key=lambda x: min(x[1][0].x(), x[1][1].x()))[1], key= lambda x: x.x()).x()
        max_x = max(max(self.objects, key=lambda x: max(x[1][0].x(), x[1][1].x()))[1], key= lambda x: x.x()).x()
        width = max_x - min_x
        min_y = min(min(self.objects, key=lambda x: min(x[1][0].y(), x[1][1].y()))[1], key= lambda x: x.y()).y()
        max_y = max(max(self.objects, key=lambda x: max(x[1][0].y(), x[1][1].y()))[1], key= lambda x: x.y()).y()
        height = max_y - min_y
        offset = QPoint(-min_x + .1*width, -min_y + .1*height)

        pixmap = QPixmap(width + .2*width, height + .2*height)
        with QPainter(pixmap) as painter:
            painter.fillRect(pixmap.rect(), QColor("#FFFFFF"))
            self.paint(painter, offset, True)

        pixmap.save(path, "PNG")
            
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