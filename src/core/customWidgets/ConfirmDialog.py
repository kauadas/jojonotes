import sys
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
)


class ConfirmDialog(QDialog):
    def __init__(self, text):
        super().__init__()
        self.setWindowTitle("Confirm")


        botoes = (
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box = QDialogButtonBox(botoes)

        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(QLabel(text))
        layout.addWidget(self.button_box)
        self.setLayout(layout)


