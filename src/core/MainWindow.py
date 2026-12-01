from PySide6.QtWidgets import (QMainWindow, QTabWidget, QToolBar)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from .markdownEditor import MarkdownEditor
from .Configs import Configs
from .NodesView import NodeCanvas

__all__ = ["MainWindow"]

class MainWindowToolBar(QToolBar):
    def __init__(self, mainwindow):
        super().__init__()
        self.mw = mainwindow
        Configs_ = QAction("Configs", mainwindow)
        Configs_.triggered.connect(self.showConfigs)
        self.addAction(Configs_)

    def showConfigs(self):
        print('l')
        configs = Configs(self.mw, self.mw.language)
        configs.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        configs.exec()
        
     

class MainWindow(QMainWindow):
    def __init__(self, app, language):
        super().__init__()
        self.tabs = QTabWidget()
        self.toolBar = MainWindowToolBar(self)
        self.addToolBar(self.toolBar)
        self.App = app
        self.language = language
        self.Profile = None
        self.setCentralWidget(self.tabs)
        self.mdeditor = MarkdownEditor(language)
        self.nodeCanvas = NodeCanvas()
<<<<<<< HEAD
        self.mdeditor.fileSystemView.model.rowsInserted.connect(self.nodeCanvas.reload)
        self.mdeditor.fileSystemView.model.rowsMoved.connect(self.nodeCanvas.reload)
        self.mdeditor.fileSystemView.model.rowsRemoved.connect(self.nodeCanvas.reload)
=======
        self.mdeditor.FileSystemView.model.rowsInserted.connect(self.nodeCanvas.reload)
        self.mdeditor.FileSystemView.model.rowsMoved.connect(self.nodeCanvas.reload)
        self.mdeditor.FileSystemView.model.rowsRemoved.connect(self.nodeCanvas.reload)
>>>>>>> f2498d68d27f32e2429809161f3a95e71471e22d
        self.mdeditor.Saved.connect(self.nodeCanvas.reload)
        
        self.tabs.addTab(self.mdeditor, "Markdown Editor")
        self.tabs.addTab(self.nodeCanvas, "Node View")
        
    def updateProfile(self, Profile=None):
        if Profile:
            self.Profile = Profile

        if self.Profile:
            with open(self.Profile.style if self.Profile.style else "default.css", encoding="utf-8") as f:
                    self.App.setStyleSheet(f.read())
                    f.close()
            
            self.mdeditor.set_root_path(self.Profile.root)
            self.mdeditor.styleMD = self.App.styleSheet()

            self.mdeditor.updateMarkdown()

            self.mdeditor.document.load(self.Profile.last_file or "")

            self.nodeCanvas.loadPath(self.Profile.root)