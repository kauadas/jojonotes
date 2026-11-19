from PySide6.QtWidgets import (QMainWindow, QTabWidget, QToolBar)
from PySide6.QtGui import QAction
from .markdownEditor import MarkdownEditor
from .Configs import Configs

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
     configs.exec()
     

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.tabs = QTabWidget()
        self.toolBar = MainWindowToolBar(self)
        self.addToolBar(self.toolBar)
        self.Profile = None
        self.setCentralWidget(self.tabs)
        self.mdeditor = MarkdownEditor()
        
        self.tabs.addTab(self.mdeditor, "Markdown Editor")

    def setProfile(self, app, Profile):
        self.Profile = Profile
        with open(Profile.style if Profile.style else "default.css", encoding="utf-8") as f:
                app.setStyleSheet(f.read())
                f.close()
        
        self.mdeditor.set_root_path(Profile.root)
        self.mdeditor.styleMD = app.styleSheet()
        self.mdeditor.update_markdown()