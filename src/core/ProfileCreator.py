from PySide6.QtWidgets import (QDialog, QFileDialog, QLineEdit, QLabel, QVBoxLayout, QHBoxLayout, QPushButton)
from pathlib import Path
from .DataClasses import Profile

__all__ = ["ProfileCreator"]
class ProfileCreator(QDialog):
    def __init__(self):
        super().__init__()
        self.VLayout = QVBoxLayout(self)

        Title = QLabel("Olá! Por favor preencha as informações abaixo para criarmos um perfil. \n" \
                        "neste perfil armazenaremos suas notas e configurações.")

        self.name_layout = QHBoxLayout()
        name = QLabel("Nome do Perfil: ")
        self.nameInput = QLineEdit()
        self.name_layout.addWidget(name, 1)
        self.name_layout.addWidget(self.nameInput, 1)

        self.root_layout = QHBoxLayout()
        rootLabel = QLabel("Pasta do Perfil: ")
        self.rootPath = ""
        self.rootInput = QPushButton("Select Dir.")
        self.rootInput.pressed.connect(self.get_root_dir)
        self.root_layout.addWidget(rootLabel, 1)
        self.root_layout.addWidget(self.rootInput, 1)

        self.style_layout = QHBoxLayout()
        StyleLabel = QLabel("Tema: ")
        self.stylePath = ""
        self.Input3 = QPushButton("Padrão.")
        self.Input3.pressed.connect(self.get_style_file)
        self.style_layout.addWidget(StyleLabel, 1)
        self.style_layout.addWidget(self.Input3, 1)

        self.buttons = QHBoxLayout()
        ok = QPushButton("ok")
        ok.pressed.connect(self.ok)
        cancel = QPushButton("cancel")
        cancel.pressed.connect(lambda: self.done(0))

        self.buttons.addWidget(ok)
        self.buttons.addWidget(cancel)

        self.VLayout.addWidget(Title, 1)
        self.VLayout.addLayout(self.name_layout, 99)
        self.VLayout.addLayout(self.root_layout, 99)
        self.VLayout.addLayout(self.style_layout, 99)
        self.VLayout.addLayout(self.buttons, 1)

    def ok(self):
        name = self.Input.text()
        self.profile = Profile(name,self.stylePath, self.rootPath)
        self.done(1)

    def get_root_dir(self):
        path = QFileDialog.getExistingDirectory(
                    self,
                    "Selecione uma pasta",
                    ""
                )
        
        if path:
            self.rootPath = path
            self.Input2.setText(Path(path).name)

    def get_style_file(self):
        path, _ = QFileDialog.getOpenFileName(
                            self,
                            "Selecione um arquivo de estilo",
                            "",
                            "*.css"
                        )
                
        if path:
            self.stylePath = path
            self.Input3.setText(Path(path).name)