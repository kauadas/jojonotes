from PySide6.QtWidgets import QMainWindow, QTabWidget
from .markdownEditor import MarkdownEditor

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.mkeditor = MarkdownEditor()
        
        self.tabs.addTab(self.mkeditor, "Markdown Editor")