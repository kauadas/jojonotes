from PySide6.QtGui import QAction, QDropEvent
from PySide6.QtCore import Qt, QPoint, Signal
from PySide6.QtWidgets import (QTreeView, QHBoxLayout, QVBoxLayout, QWidget,
                                QFileSystemModel, QPushButton, QInputDialog, QMenu,
                                  QAbstractItemView, QMessageBox)
from pathlib import Path
import os

__all__ = ["TreeFileView"]

class ButtonBar(QWidget):
    def __init__(self, treefileview: TreeFileView, language):
        super().__init__()
        self.tree_ = treefileview
        self.language = language
        self.blayout = QHBoxLayout(self)

        button_unselect = QPushButton(language["TreeFileView"]["button_unselect"])
        add_file = QPushButton("+")
        mkdir = QPushButton(language["TreeFileView"]["mkdir"])
        delete = QPushButton("-")
        button_unselect.clicked.connect(lambda: self.tree_.tree.setCurrentIndex(self.tree_.model.index(self.tree_.RootPath)))
        add_file.clicked.connect(self.newfile)
        mkdir.clicked.connect(self.newdir)
        delete.clicked.connect(self.delfile)
        self.blayout.addWidget(button_unselect)
        self.blayout.addWidget(add_file)
        self.blayout.addWidget(mkdir)
        self.blayout.addWidget(delete)
        


    def newfile(self, *args):
        path = (self.tree_.getPath() or self.tree_.RootPath) + "/"
        print(path)
        filename, ok = QInputDialog.getText(None, "file name", self.language["TreeFileView"]["file_name"])
        if ok and path:
            extension = "*."+filename.split(".")[-1]
            if extension in self.tree_.filters:
                f = open(path+filename, "x")
                f.close()

            else:
                QMessageBox.warning(self, "aviso", self.language["TreeFileView"]["file_extension_warning"])

    def newdir(self, *args):
        path = (self.tree_.getPath() or self.tree_.RootPath) + "/"
        dirname, ok = QInputDialog.getText(None, "dir name", self.language["TreeFileView"]["dir_name"])
        if ok and path:
            index = self.tree_.model.index((self.tree_.getPath() or self.tree_.RootPath))
            self.tree_.model.mkdir(index, dirname)

    def delfile(self, *args):
        file = self.tree_.getFile() or self.tree_.getPath()
        if file and file != self.tree_.RootPath:
            reply = QMessageBox.warning(
            self,
            "delete file",
            self.language["TreeFileView"]["del_file_warning"],
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.tree_.model.remove(self.tree_.tree.currentIndex())

        
class TreeFileView(QWidget):
    def __init__(self, language, filters: list[str] = ["*.md"]):
        super().__init__()
        self.vlayout = QVBoxLayout(self)
        self.buttons = ButtonBar(self, language)

        self.RootPath = ""
        self.filters = filters
        self.language = language

        self.model = QFileSystemModel()
        self.model.setReadOnly(False)
        self.model.setRootPath("~/")
        self.model.setNameFilters(filters)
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

        self.context_menu_options = {}

        self.vlayout.addWidget(self.buttons, 1)
        self.vlayout.addWidget(self.tree, 99)

    def show_context_menu(self, pos: QPoint):
        file = self.getFile()
        if not file:
            return

        menu = QMenu(self)
        
        actions = []

        for i in self.context_menu_options.keys():
            action = QAction(i)
            actions.append(action)
            menu.addAction(action)
            menu.addSeparator()

        for i, action in zip(self.context_menu_options.values(), actions):
            if i:
                action.triggered.connect(i)

        menu.addSeparator()
        remove = QAction(self.language["TreeFileView"]["remove"])
        menu.addAction(remove)
        remove.triggered.connect(self.buttons.delfile)

        global_pos = self.tree.mapToGlobal(pos)
        menu.exec(global_pos)

    def setPath(self, path: str):
        self.tree.setRootIndex(self.model.index(path))
        self.tree.setCurrentIndex(self.model.index(path))
        widget = self.tree.currentIndex().data()
        print("f", widget)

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
