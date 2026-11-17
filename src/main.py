from PySide6.QtWidgets import QApplication
from core.MainWindow import MainWindow

if __name__ == "__main__":
    app = QApplication([])
    window = MainWindow()
    window.setStyleSheet("""
background-color: #282a36;
color: #f8f8f2;
""")
    window.show()
    app.exec()
