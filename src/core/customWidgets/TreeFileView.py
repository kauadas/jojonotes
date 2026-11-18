from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QPoint
from PySide6.QtWidgets import (QTreeView, QHBoxLayout, QVBoxLayout, QWidget,
                                QFileSystemModel, QPushButton, QInputDialog, QMenu, QFileDialog, QAbstractItemView)
from pathlib import Path
import os

from .Dialogs import ConfirmDialog

class ButtonBar(QWidget):
    def __init__(self, treefileview: TreeFileView):
        super().__init__()
        self.tree_ = treefileview
        self.blayout = QHBoxLayout(self)

        b1 = QPushButton("Root")
        b2 = QPushButton("+")
        b4 = QPushButton("mkdir")
        b3 = QPushButton("-")
        b1.clicked.connect(lambda: self.tree_.tree.setCurrentIndex(self.tree_.model.index(self.tree_.RootPath)))
        b2.clicked.connect(self.newfile)
        b4.clicked.connect(self.newdir)
        b3.clicked.connect(self.delfile)
        self.blayout.addWidget(b1)
        self.blayout.addWidget(b2)
        self.blayout.addWidget(b4)
        self.blayout.addWidget(b3)
        


    def newfile(self, *args):
        path = (self.tree_.getPath() or self.tree_.RootPath) + "/"
        print(path)
        filename, ok = QInputDialog.getText(None, "file name", "nome do arquivo")
        if ok and path:
            f = open(path+filename, "x")
            f.close()

    def newdir(self, *args):
        path = (self.tree_.getPath() or self.tree_.RootPath) + "/"
        dirname, ok = QInputDialog.getText(None, "dir name", "nome da pasta")
        if ok and path:
            index = self.tree_.model.index((self.tree_.getPath() or self.tree_.RootPath))
            self.tree_.model.mkdir(index, dirname)

    def delfile(self, *args):
        file = self.tree_.getFile() or self.tree_.getPath()
        if file and file != self.tree_.RootPath:
            dialog = ConfirmDialog("deseja deletar este arquivo? \n" + file)
            if dialog.exec():
                self.tree_.model.remove(self.tree_.tree.currentIndex())
        
class TreeFileView(QWidget):
    def __init__(self, filters: list[str] = ["*.md"]):
        super().__init__()
        self.vlayout = QVBoxLayout(self)

        self.buttons = ButtonBar(self)

        self.RootPath = ""
        self.model = QFileSystemModel()
        self.model.setReadOnly(False)
        self.model.setRootPath("~/")
        self.model.setNameFilters(["*.md"])
        self.model.setNameFilterDisables(False)
        self.tree = QTreeView()
        self.tree.setDragEnabled(True)
        self.tree.setAcceptDrops(True)
        self.tree.setDropIndicatorShown(True)
        self.tree.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.tree.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.tree.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self.tree.setModel(self.model)
        for column in range(1, self.model.columnCount()):
            self.tree.setColumnHidden(column, True)

        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.show_context_menu)

        self.context_menu_options = {
            "save": None,
            "load": None
        }

        self.vlayout.addWidget(self.buttons, 1)
        self.vlayout.addWidget(self.tree, 99)

    def show_context_menu(self, pos: QPoint):
        file = self.getFile()
        if not file:
            return

        # 3. Create the QMenu and add QActions
        menu = QMenu(self)
        
        actions = []

        menu.addSection("Options")
        for i in self.context_menu_options.keys():
            action = QAction(i)
            actions.append(action)
            menu.addAction(action)
            menu.addSeparator()

        for i, action in zip(self.context_menu_options.values(), actions):
            if i:
                action.triggered.connect(i)

        menu.addSection("File")
        menu.addSeparator()
        remove = QAction("remove")
        menu.addAction(remove)
        remove.triggered.connect(self.buttons.delfile)

        # 4. Map local widget coordinates to global screen coordinates and execute
        global_pos = self.tree.mapToGlobal(pos)
        menu.exec(global_pos)

    def MoveTo(self):
        path = self.getFile() or self.getPath()
        name = Path(path).name
        path_to_move = QFileDialog.getExistingDirectory(None, "Move to", path)
        if path_to_move:
            os.replace(path, path_to_move+"/"+name)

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
