from PySide6.QtWidgets import (QGraphicsSceneDragDropEvent, QGraphicsSceneMouseEvent, QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, 
                               QGraphicsTextItem, QGraphicsPathItem)
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QMouseEvent, QPainter, QBrush, QColor, QPen, QPainterPath
import random

edge_colors = [QColor("#ff5555"), QColor("#bd93f9"), QColor("#8be9fd")]

class Edge(QGraphicsPathItem):
    def __init__(self, node0: Node, node1: Node):
        super().__init__()
        self.node0 = node0
        self.node1 = node1
        self.setPen(QPen(random.choice(edge_colors), 2.5))

    def updatePath(self):
        print('updated')

        if self.node0.scenePos().x() > self.node1.scenePos().x():
            self.node0, self.node1 = self.node1, self.node0

        p1 = self.node0.scenePos()
        p2 = self.node1.scenePos()

        path = QPainterPath(p1)
        dx = abs(p2.x() - p1.x()) * 0.5
        ctrl1 = QPointF(p1.x() + dx, p1.y())
        ctrl2 = QPointF(p2.x() - dx, p2.y())
        path.cubicTo(ctrl1, ctrl2, p2)
        self.setPath(path)

class NodeCanvas(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene_ = QGraphicsScene(-2000, -2000, 4000, 4000)
        self.setScene(self.scene_)
        self.setRenderHint(QPainter.Antialiasing)

    def add_connection(self, node0, node1):
        new_path = Edge(node0, node1)
        new_path.updatePath()
        self.scene_.addItem(new_path)
        node0.paths.append(new_path)
        node1.paths.append(new_path)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:

        return super().mouseMoveEvent(event)

class Node(QGraphicsEllipseItem):
    def __init__(self,title, x, y, size):
        super().__init__(-size/2,-size/2, size, size)
        self.setPos(x, y)
        self.size = size
        self.setBrush(QBrush(QColor("#2d2d30")))
        self.setPen(QPen(QColor("#555555"), 1.5))
        self.setFlags(QGraphicsEllipseItem.ItemIsMovable | QGraphicsEllipseItem.ItemIsSelectable)
        self.label = QGraphicsTextItem(title, self)
        self.label.setDefaultTextColor(Qt.white)
        self.label.setPos(-size/2,size/2)
        self.paths = []

    def mouseMoveEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        if self.isSelected():
            for path in self.paths:
                path.updatePath()

        return super().mouseMoveEvent(event)

if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    from Nodes.FileNodes import getNodes
    from pathlib import Path
    import random
    app = QApplication([])

    view = NodeCanvas()
    nodes_json = getNodes("/home/kstocker/Documentos/programação/jojonotes/notes")
    nodes = {}
    x, y = 150, 150
    for n, f in nodes_json.items():
        n = Path(n).name
        node = Node(n, x, y, 80 + len(f)*20)
        view.scene_.addItem(node)
        nodes[n] = node

        x += random.choice([-240,240])
        y += random.choice([-240,240])

    for n, f in nodes_json.items():
        n = Path(n).name
        for n2 in f:
            n2 = Path(n2).name
            view.add_connection(nodes[n], nodes[n2])

    
    view.resize(800, 600)
    view.show()

    app.exec()