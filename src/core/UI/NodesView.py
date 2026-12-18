from PySide6.QtWidgets import (QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, 
                               QGraphicsTextItem, QGraphicsPathItem, QGraphicsItem)
from PySide6.QtCore import Qt, QPointF, QTimer
from PySide6.QtGui import QMouseEvent, QPainter, QColor, QPen, QPainterPath
from ..Nodes.FileNodes import getNodes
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


class Node(QGraphicsEllipseItem):
    def __init__(self, parent, title, x, y, size, color):
        super().__init__(-size/2,-size/2, size, size)
        self.parent = parent
        self.setPos(x, y)
        self.size = size
        self.setBrush(color)
        self.setPen(QPen(QColor("#555555"), 1.5))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.label = QGraphicsTextItem(Path(title).name, self)
        self.label.setDefaultTextColor(Qt.white)      
        self.label.setPos(-size/2,size/2)
        self.paths = {}
        

    def updatePaths(self):
        for path in self.paths.values():
                        path.updatePath()

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self.updatePaths()
            if not self.parent.timer.isActive():
                self.parent.timer.start()

        return super().itemChange(change, value)


class MagneticForces:
     def RepulsionForce(self, n1, n2, dist):
        max_size = max(n1.size, n2.size)
        FR = KR/(max(1e-12, dist**2)) if dist < max_size*2 else 0
        return FR

     def AttractionForce(self, n1, n2, dist):
        max_size = max(n1.size, n2.size)
        FP = KP*(abs(dist)) if (n1 in n2.paths and dist > max_size*2.3) else 0
        return FP


     def updateForces(self, nodes):
        threshold = 0.001
        moving = False
        for n1 in nodes.values():
            if n1.isSelected(): continue
            p1 = n1.scenePos()
            delta_x = 0
            delta_y = 0
            for n2 in nodes.values():
                if n1 == n2 or n1.size > n2.size: continue
                
                p2 = n2.scenePos()
                dist = max(n1.size, math.dist((p1.x(), p1.y()), (p2.x(), p2.y())))
                dx = p2.x() - p1.x()
                dy = p2.y() - p1.y()
                cos = dx/dist
                sen = dy/dist

                FR = self.RepulsionForce(n1, n2, dist)

                FP = self.AttractionForce(n1, n2, dist)

                F = FP - FR

                Fx = F*cos
                Fy = F*sen
                delta_x += Fx/n1.size
                delta_y += Fy/n1.size

            #print(delta_x, delta_y)
            if abs(delta_x) > 0 or abs(delta_y) > 0:
                moving = True
                n1.setPos(p1.x() + delta_x, p1.y() + delta_y)

        return moving

class NodeCanvas(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.path = ""
        self.scene_ = QGraphicsScene(-2000, -2000, 4000, 4000)
        self.moving = False
        self.last_move = None
        self.magnetic = MagneticForces()
        self.setScene(self.scene_)
        self.setRenderHint(QPainter.Antialiasing)

        self.nodes = {}
        self.nodes_pos = {}
        self.timer = QTimer(self)
        self.timer.setInterval(25)
        self.timer.timeout.connect(self.updateSimulation)
        self.timer.start()
        

    def updateSimulation(self):
         if self.nodes:
            moving = self.magnetic.updateForces(self.nodes)
            if not moving:
                self.timer.stop()

    def addConnection(self, node0, node1):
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
        pos_path = Path(self.path) / NODEFILE
        if os.path.isfile(pos_path):
             with pos_path.open(encoding="utf-8") as f:
                  self.nodes_pos = json.load(f)
                  

        x, y = -1000, 0
        len_nodes = len(nodes_json.items())
        for n, f in nodes_json.items():
            if n in self.nodes_pos:
                 x,y = self.nodes_pos[n]

            else:
                dp = random.choice([-120,120])
                porcent_x = random.randint(0, 100)
                x += dp * porcent_x/100
                y += dp * (100 - porcent_x)/100

            length = len(f) + sum([len(nodes_json.get(i, [])) for i in f])
            size = 20 + length*(120//len_nodes)
            color = min(size // 95, len(colors) - 1)
            node = Node(self, n, x, y, size, colors[color])
            self.scene_.addItem(node)
            self.nodes[n] = node

        for n, f in nodes_json.items():
            for n2 in f:
                if n2 in self.nodes:
                    self.addConnection(self.nodes[n], self.nodes[n2])

    def reload(self):
        if self.path:
            self.save()
            self.loadPath(self.path)

    def save(self):
        if not self.path:
            return

        for name, node in self.nodes.items():
            pos = node.scenePos()
            self.nodes_pos[name] = [pos.x(), pos.y()]

        path = Path(self.path) / NODEFILE

        with path.open("w", encoding="utf-8") as f:
            json.dump(self.nodes_pos, f, indent=4)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if (event.button() == Qt.MouseButton.RightButton):
            self.moving = True

        elif (event.button() == Qt.MouseButton.LeftButton):
             self.timer.start()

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
                    self.last_move = None

        return super().mouseReleaseEvent(event)


    

if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    
    app = QApplication([])

    view = NodeCanvas()
    view.loadPath("/home/kstocker/Documentos/programação/jojonotes/notes")
    
    
    view.resize(800, 600)
    view.show()

    app.exec()