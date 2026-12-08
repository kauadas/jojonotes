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
        self.setMovable(False)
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
        self.mdeditor.fileSystemView.model.rowsInserted.connect(self.nodeCanvas.reload)
        self.mdeditor.fileSystemView.model.rowsMoved.connect(self.nodeCanvas.reload)
        self.mdeditor.fileSystemView.model.rowsRemoved.connect(self.nodeCanvas.reload)

        self.mdeditor.Saved.connect(self.nodeCanvas.reload)
        self.mdeditor.fileSystemView.delFile.connect(self.onDeleteFile)
        self.mdeditor.fileSystemView.renameFile.connect(self.onRenameFile)
        
        self.tabs.addTab(self.mdeditor, "Markdown Editor")
        self.tabs.addTab(self.nodeCanvas, "Node View")
        
    def updateProfile(self, Profile=None):
        if Profile:
            self.Profile = Profile

        if self.Profile:
            style = self.Profile.resolveStyle()
            self.App.setStyleSheet(style.interface)
            
            self.mdeditor.set_root_path(self.Profile.root)
            self.mdeditor.styleMD = style.preview

            self.mdeditor.renderMarkdown()

            self.mdeditor.document.load(self.Profile.last_file or "")

            self.nodeCanvas.loadPath(self.Profile.root)

    def onDeleteFile(self, file):
        if file == self.mdeditor.actualPath:
            self.mdeditor.actualPath = ""
            self.mdeditor.updatePathLabel()

    def onRenameFile(self, old, new):
        if old == self.mdeditor.actualPath:
            self.mdeditor.actualPath = new
            self.mdeditor.updatePathLabel()