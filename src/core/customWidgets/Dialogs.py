import sys
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton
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


class FileDialog(QDialog):
    def __init__(self):
            super().__init__()
            self.setWindowTitle("Confirm")
            self.layout_ = QVBoxLayout(self)
            

            text = QLabel("o que deseja fazer com este arquivo? ")
            self.layout_.addWidget(text)
            self.hlayout = QHBoxLayout()

            save = QPushButton("Save")
            save.clicked.connect(self.save)
            load = QPushButton("Load")
            load.clicked.connect(self.load)

            self.hlayout.addWidget(save)
            self.hlayout.addWidget(load)
            self.layout_.addLayout(self.hlayout)


    def save(self):
         self.done(1)

    def load(self):
         self.done(2)

    