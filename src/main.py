from PySide6.QtWidgets import QApplication
from core.MainWindow import MainWindow

if __name__ == "__main__":
    app = QApplication([])
    window = MainWindow()

    app.setStyleSheet("""
    * {
        background-color: #282a36;
        color: #f8f8f2;
    }

    MarkdownEditor #MDPathLabel {
        border: 2px solid #bd93f9;
        border-radius: 10px
    }

""")
    
    window.show()
    app.exec()

