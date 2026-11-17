from PySide6.QtWidgets import QApplication
from core.customWidgets.markdownEditor import MarkDownEditor

if __name__ == "__main__":
    app = QApplication([])
    window = MarkDownEditor()
    window.show()
    app.exec()
