from PySide6.QtWidgets import (QGraphicsSceneDragDropEvent, QGraphicsSceneMouseEvent, QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, 
                               QGraphicsTextItem, QGraphicsPathItem)
from PySide6.QtCore import Qt, QPointF, QTimer
from PySide6.QtGui import QMouseEvent, QPainter, QBrush, QColor, QPen, QPainterPath
from .Nodes.FileNodes import getNodes
from pathlib import Path
import random
import json
import os
import math

colors = [QColor("#ff5555"), QColor("#bd93f9"), QColor("#8be9fd")]
KR = 64e+5
KP = 0.5
NODEFILE = "NodeFile.json"

__all__ = ["NodeCanvas"]

class Edge(QGraphicsPathItem):
    def __init__(self, node0: Node, node1: Node):
        super().__init__()
        self.node0 = node0
        self.node1 = node1
        self.setPen(QPen(QColor("#555555"), 2.5))

    def updatePath(self):
        p1 = self.node0.scenePos()
        p2 = self.node1.scenePos()

        path = QPainterPath(p1)
        self.setZValue(-1)
        dx = (p2.x() - p1.x()) * 0.5
        ctrl1 = QPointF(p1.x() + dx, p1.y())
        ctrl2 = QPointF(p2.x() - dx, p2.y())
        path.cubicTo(ctrl1, ctrl2, p2)
        self.setPath(path)

class NodeCanvas(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.path = ""
        self.scene_ = QGraphicsScene(-2000, -2000, 4000, 4000)
        self.moving = False
        self.last_move = None
        self.setScene(self.scene_)
        self.setRenderHint(QPainter.Antialiasing)
        self.timer = QTimer()
        self.timer.setInterval(10)
        self.timer.timeout.connect(self.magnetic)
        self.timer.start()
        self.nodes = {}
        self.nodes_pos = {}
        

    def add_connection(self, node0, node1):
        if node0 in node1.paths or node1 in node0.paths:
            return
        
        new_path = Edge(node0, node1)
        new_path.updatePath()
        self.scene_.addItem(new_path)
        node0.paths[node1] = new_path
        node1.paths[node0] = new_path

    def loadPath(self, path):
        self.scene_.clear()
        self.path = path
        nodes_json = getNodes(path)
        self.nodes = {}
        self.nodes_pos = {}
        pos_path = self.path+"/"+NODEFILE
        if os.path.isfile(pos_path):
             with open(pos_path, encoding="utf-8") as f:
                  self.nodes_pos = json.load(f)
                  f.close()

        x, y = -1000, 0
        for n, f in nodes_json.items():
            if n in self.nodes_pos:
                 x,y = self.nodes_pos[n]

            else:
                dp = random.choice([-120,120])
                porcent_x = random.randint(0, 100)
                x += dp * porcent_x/100
                y += dp * (100 - porcent_x)/100

            size = 20 + len(f)*15
            color = size // 95 * len(colors)
            color = int(min(len(colors)-1, color))
            node = Node(n, x, y, size, colors[color])
            self.scene_.addItem(node)
            self.nodes[n] = node

        for n, f in nodes_json.items():
            for n2 in f:
                if n2 in self.nodes:
                    self.add_connection(self.nodes[n], self.nodes[n2])

    def reload(self):
        if self.path:
            self.save()
            self.loadPath(self.path)

    def save(self):
        for n, v in self.nodes.items():
             pos = v.scenePos()
             self.nodes_pos[n] = [pos.x(), pos.y()]
        with open(self.path+"/"+NODEFILE, "w", encoding="utf-8") as f:
             json.dump(self.nodes_pos, f, indent=4)

    def magnetic(self):
        for n1 in self.nodes.values():
            if n1.isSelected(): continue
            p1 = n1.scenePos()
            delta_x = 0
            delta_y = 0
            for n2 in self.nodes.values():
                if n1 == n2 or n1.size > n2.size: continue
                p2 = n2.scenePos()
                dist = max(n1.size, math.dist((p1.x(), p1.y()), (p2.x(), p2.y())))
                dx = p2.x() - p1.x()
                dy = p2.y() - p1.y()
                cos = dx/dist
                sen = dy/dist

                max_size = max(n1.size, n2.size)
                FR = KR/(max(1e-12, dist**2)) if dist < max_size*2 else 0

                FP = KP*(abs(dist)) if (n1 in n2.paths and dist > max_size*2.3) else 0

                F = FP - FR

                Fx = F*cos
                Fy = F*sen
                delta_x += Fx/n1.size
                delta_y += Fy/n1.size


            #print(delta_x, delta_y)
            if delta_x != 0 or delta_y != 0:
                n1.setPos(p1.x() + delta_x, p1.y() + delta_y)
                n1.updatePaths()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if (event.button() == Qt.MouseButton.RightButton):
            self.moving = True
        return super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        pos = event.pos()
        if self.moving and self.last_move:
            delta = pos - self.last_move
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())

        self.last_move = pos
        return super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if (event.button() == Qt.MouseButton.RightButton):
                    self.moving = False
        return super().mouseReleaseEvent(event)

class Node(QGraphicsEllipseItem):
    def __init__(self,title, x, y, size, color):
        super().__init__(-size/2,-size/2, size, size)
        self.setPos(x, y)
        self.size = size
        self.setBrush(color)
        self.setPen(QPen(QColor("#555555"), 1.5))
        self.setFlags(QGraphicsEllipseItem.ItemIsMovable | QGraphicsEllipseItem.ItemIsSelectable)
        self.label = QGraphicsTextItem(Path(title).name, self)
        self.label.setDefaultTextColor(Qt.white)        
        self.label.setPos(-size/2,size/2)
        self.paths = {}

    def updatePaths(self):
        for path in self.paths.values():
                        path.updatePath()

    def mouseMoveEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        if self.isSelected():
            self.updatePaths()

        return super().mouseMoveEvent(event)

    

if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    
    app = QApplication([])

    view = NodeCanvas()
    view.loadPath("/home/kstocker/Documentos/programação/jojonotes/notes")
    
    
    view.resize(800, 600)
    view.show()

    app.exec()