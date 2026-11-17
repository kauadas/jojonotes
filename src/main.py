from PySide6.QtWidgets import QApplication
from core.markdownEditor import MarkDownEditor

if __name__ == "__main__":
    app = QApplication([])
    window = MarkDownEditor()
    window.show()
    app.exec()
