from PySide6.QtWidgets import (QMainWindow, QTabWidget, QToolBar)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from .markdownEditor import MarkdownEditor
from .Configs import Configs
from .NodesView import NodeCanvas

class MainWindowToolBar(QToolBar):
    def __init__(self, mainwindow):
        super().__init__()
        self.mw = mainwindow
        Configs_ = QAction("Configs", mainwindow)
        Configs_.triggered.connect(self.showconfigs)
        self.addAction(Configs_)

    def showconfigs(self):
        print('l')
        configs = Configs(self.mw)
        configs.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        configs.exec()
        
     

class MainWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self.tabs = QTabWidget()
        self.toolBar = MainWindowToolBar(self)
        self.addToolBar(self.toolBar)
        self.App = app
        self.Profile = None
        self.setCentralWidget(self.tabs)
        self.mdeditor = MarkdownEditor()
        self.nodeCanvas = NodeCanvas()
        self.mdeditor.tree_.model.rowsInserted.connect(self.nodeCanvas.reload)
        self.mdeditor.tree_.model.rowsMoved.connect(self.nodeCanvas.reload)
        self.mdeditor.tree_.model.rowsRemoved.connect(self.nodeCanvas.reload)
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

            self.mdeditor.update_markdown()
            if self.Profile.last_file:
                self.mdeditor.load(self.Profile.last_file)

            self.nodeCanvas.loadPath(self.Profile.root)