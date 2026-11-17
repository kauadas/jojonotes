from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import (QTreeView, QHBoxLayout, QVBoxLayout, QWidget,
                                QFileSystemModel, QPushButton, QInputDialog, QDialog)
from pathlib import Path

from .ConfirmDialog import ConfirmDialog

class ButtonBar(QWidget):
    def __init__(self, treefileview: TreeFileView):
        super().__init__()
        self.tree_ = treefileview
        self.blayout = QHBoxLayout(self)
        b1 = QPushButton("↑")
        b2 = QPushButton("+")
        b3 = QPushButton("-")
        b1.clicked.connect(self.backward)
        b2.clicked.connect(self.newfile)
        b3.clicked.connect(self.delfile)
        self.blayout.addWidget(b1)
        self.blayout.addWidget(b2)
        self.blayout.addWidget(b3)

    def backward(self, *args):
        path = self.tree_.getPath()
        path = str(Path(path).parent)
        self.tree_.setPath(path)

    def newfile(self, *args):
        path = self.tree_.getPath() + "/"
        print(path)
        filename, ok = QInputDialog.getText(None, "file name", "nome do arquivo")
        if ok and path:
            f = open(path+filename, "x")
            f.close()

    def delfile(self, *args):
        file = self.tree_.getFile()
        if file:
            dialog = ConfirmDialog("deseja deletar este arquivo? \n" + file)
            if dialog.exec():
                self.tree_.model.remove(self.tree_.tree.currentIndex())
        


class TreeFileView(QWidget):
    def __init__(self):
        super().__init__()
        self.vlayout = QVBoxLayout(self)

        self.buttons = ButtonBar(self)

        self.model = QFileSystemModel()
        self.model.setRootPath("~/")
        self.model.setNameFilters(["*.md"])
        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.doubleClicked.connect(self.on_double_click)

        self.vlayout.addWidget(self.buttons, 1)
        self.vlayout.addWidget(self.tree, 99)

    def on_double_click(self, _):
        if self.model.isDir(_):
            print("dir")
            self.setPath(self.model.filePath(_))

        else:
            self.file_select(_)

    def file_select(self, _):
        print(self.model.filePath(_))

    
    def setPath(self, path: str):
        self.tree.setRootIndex(self.model.index(path))
        self.tree.setCurrentIndex(self.model.index(path))

    def getPath(self):
        path = self.model.filePath(self.tree.currentIndex())
        if self.model.isDir(self.tree.currentIndex()):
            return path
        
        return str(Path(path).parent)

    def getFile(self):
        path = self.model.filePath(self.tree.currentIndex())
        if self.model.isDir(self.tree.currentIndex()):
            return None
        
        return path

if __name__ == '__main__':
    from PySide6.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    editor = TreeFileView()
    editor.setPath("/home/kstocker/")
    editor.setWindowTitle("Editor PySide6 com Numeração de Linhas")
    editor.resize(800, 600)
    editor.show()
    sys.exit(app.exec())
