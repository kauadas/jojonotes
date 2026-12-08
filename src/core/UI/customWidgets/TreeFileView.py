from PySide6.QtGui import QAction, QKeySequence, QGuiApplication, QShortcut
from PySide6.QtCore import Qt, QPoint, QMimeData, QUrl, QDir, Signal
from PySide6.QtWidgets import (
    QTreeView, 
    QHBoxLayout, 
    QVBoxLayout, QWidget,
    QFileSystemModel,
    QPushButton,
    QInputDialog,
    QMenu,
    QAbstractItemView,
    QMessageBox)
from pathlib import Path
from ...utils.FileSystem import get_unique_name
import os
import shutil

__all__ = ["TreeFileView"]

class ButtonBar(QWidget):
    def __init__(self, treefileview: TreeFileView, language):
        super().__init__()
        self.fileView = treefileview
        self.language = language
        self.blayout = QHBoxLayout(self)

        button_unselect = QPushButton(language.get("button_unselect", "TreeFileView", "unselect all"))
        add_file = QPushButton("+")
        mkdir = QPushButton(language.get("mkdir", "TreeFileView", "create a dir"))
        delete = QPushButton("-")
        button_unselect.clicked.connect(lambda: self.fileView.tree.setCurrentIndex(self.fileView.model.index(self.fileView.RootPath)))
        add_file.clicked.connect(self.newfile)
        mkdir.clicked.connect(self.newdir)
        delete.clicked.connect(self.delfile)
        self.blayout.addWidget(button_unselect)
        self.blayout.addWidget(add_file)
        self.blayout.addWidget(mkdir)
        self.blayout.addWidget(delete)
        


    def newfile(self, *args):
        path = (self.fileView.getPath() or self.fileView.RootPath) + "/"
        print(path)
        filename, ok = QInputDialog.getText(None, "file name", self.language.get("file_name", "TreeFileView", "unselect all"))
        if ok and path:
            extension = "*"+os.path.splitext(filename)[1]
            if extension in self.fileView.filters:
                f = open(path+filename, "x")
                f.close()

            else:
                QMessageBox.warning(self, "aviso", self.language.get("file_extension_warning", "TreeFileView", "unselect all"))

    def newdir(self, *args):
        path = (self.fileView.getPath() or self.fileView.RootPath) + "/"
        dirname, ok = QInputDialog.getText(None, "dir name", self.language.get("dir_name", "TreeFileView", "set the dir name"))
        if ok and path:
            index = self.fileView.model.index((self.fileView.getPath() or self.fileView.RootPath))
            self.fileView.model.mkdir(index, dirname)

    def delfile(self, *args):
        selection_model = self.fileView.tree.selectionModel()
        if not selection_model: return

        selected_rows = selection_model.selectedRows(0)
        if not selected_rows: return

        model = self.fileView.tree.model()
        for index in selected_rows:
            file = model.filePath(index)
            if file and file != self.fileView.RootPath:
                reply = QMessageBox.warning(
                self,
                "delete file",
                self.language.get("del_file_warning", "TreeFileView", "del file? {filename}").format(filename=file),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
                )

                if reply == QMessageBox.StandardButton.Yes:
                    self.fileView.model.remove(index)
                    self.fileView.delFile.emit(file)

class ClipBoard:
    def __init__(self, fileView):
        self.fileView = fileView
        copy_hotkey = QShortcut(QKeySequence.StandardKey.Copy, self.fileView)
        copy_hotkey.activated.connect(self.copy_files)
        paste_hotkey = QShortcut(QKeySequence.StandardKey.Paste, self.fileView)
        paste_hotkey.activated.connect(self.paste_files)
        

    def copy_files(self):
        selection_model = self.fileView.tree.selectionModel()
        if not selection_model: return

        selected_rows = selection_model.selectedRows(0)
        if not selected_rows: return

        model = self.fileView.tree.model()
        urls = []
        for index in selected_rows:
            file_path = model.filePath(index)
            urls.append(QUrl.fromLocalFile(file_path))

        mime_data = QMimeData()
        mime_data.setUrls(urls)
        QGuiApplication.clipboard().setMimeData(mime_data)

    def paste_files(self):
        mime_data = QGuiApplication.clipboard().mimeData()
        if not mime_data or not mime_data.hasUrls: return
        model = self.fileView.tree.model()
        actual_path = self.fileView.getPath()
        if os.path.exists(actual_path):
            target_path = actual_path

        else:
            target_path = model.rootPath()

        for url in mime_data.urls():
            if not url.isLocalFile(): continue

            src = url.toLocalFile()
            if not os.path.exists:
                continue

            filename = os.path.basename(src)
            dest = get_unique_name(target_path, filename)

            try:
                if os.path.isdir(src):
                    shutil.copytree(src, dest)

                else:
                    shutil.copy2(src, dest)

            except Exception as e:
                QMessageBox.warning(self.fileView, "paste error", self.fileView.language.get("copy_paste_error", default="error pasting {filename}").format(filename=filename, e=e))


class TreeFileView(QWidget):
    delFile = Signal(str)
    renameFile = Signal(str, str)
    def __init__(self, language, filters = None):
        super().__init__()
        self.vlayout = QVBoxLayout(self)
        self.buttons = ButtonBar(self, language)

        self.RootPath = ""
        self.filters = filters if filters is not None else ["*.md"]
        self.language = language

        self.clipboard = ClipBoard(self)

        self.model = QFileSystemModel()
        self.model.setReadOnly(False)
        self.model.setRootPath(str(Path.home()))
        self.model.setNameFilters(self.filters)
        self.model.setNameFilterDisables(False)
        self.tree = QTreeView()
        self.tree.setHeaderHidden(True)
        self.tree.setSelectionMode(QAbstractItemView.ExtendedSelection)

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

        self.setPath(str(Path.home()))

    def show_context_menu(self, pos: QPoint):
        file = self.getFile()
        if not file:
            return

        menu = QMenu(self)
        actions = []

        rename = QAction(self.language.get("rename_title", "TreeFileView", "rename"))
        menu.addAction(rename)
        rename.triggered.connect(self.rename)

        for name, callback in self.context_menu_options.items():
            action = QAction(name)
            if callback:
                action.triggered.connect(callback)
            actions.append(action)
            menu.addAction(action)
            menu.addSeparator()
                

        menu.addSeparator()
        remove = QAction(self.language.get("remove", "TreeFileView", "remove"))
        menu.addAction(remove)
        remove.triggered.connect(self.buttons.delfile)

        global_pos = self.tree.mapToGlobal(pos)
        menu.exec(global_pos)

    def setPath(self, path: str):
        self.tree.setRootIndex(self.model.index(path))
        self.tree.setCurrentIndex(self.model.index(path))
        widget = self.tree.currentIndex().data()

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

    def rename(self):
        path = self.model.filePath(self.tree.currentIndex())
        parent = os.path.dirname(path)
        to, _ = QInputDialog.getText(self, self.language.get("rename_title", "TreeFileView", "rename"), self.language.get("rename_text", "TreeFileView", "change the name"))

        if to:
            if os.path.isfile(path):
                _, ext = os.path.splitext(path)
                _, new_ext = os.path.splitext(to)
                if not new_ext:
                    to += ext
                target = str(Path(parent) / to)
                if target != path:
                    target = get_unique_name(parent, to)
                
                
            shutil.move(path, target)
            self.renameFile.emit(path, target)