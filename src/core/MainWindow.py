from PySide6.QtWidgets import QMainWindow, QTabWidget
from .markdownEditor import MarkDownEditor

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.mkeditor = MarkDownEditor()
        self.tabs.addTab(self.mkeditor, "Markdown Editor")