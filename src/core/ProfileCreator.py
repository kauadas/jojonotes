from PySide6.QtWidgets import (QDialog, QFileDialog, QLineEdit, QLabel,
                                QVBoxLayout, QHBoxLayout, QPushButton,
                                QInputDialog)
from PySide6.QtCore import Qt

from pathlib import Path
from .utils.DataClasses import Profile
import os

__all__ = ["ProfileCreator"]

class LanguageSelect(QInputDialog):
    def __init__(self, EXECUTABLE_PATH):
        super().__init__()
        language_path = EXECUTABLE_PATH + "/languages"
        if os.path.isdir(language_path):
            files = [i for i in os.listdir(language_path) if i.endswith(".json")]

        if files:
            file, _ = self.getItem(None, "language", "select your language", files)
            self.file = EXECUTABLE_PATH + f"/languages/{file}" if file else files[0]


class ProfileCreator(QDialog):
    def __init__(self, language: dict):
        super().__init__()
        self.VLayout = QVBoxLayout(self)

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self.language = language

        Title = QLabel(language["ProfileCreator"]["Title"])

        self.name_layout = QHBoxLayout()
        name = QLabel(language["Configs"]["ProfileName"])
        self.nameInput = QLineEdit()
        self.name_layout.addWidget(name, 1)
        self.name_layout.addWidget(self.nameInput, 1)

        self.root_layout = QHBoxLayout()
        rootLabel = QLabel(language["Configs"]["ChangeProfile"])
        self.rootPath = ""
        self.rootInput = QPushButton(language["select_path"])
        self.rootInput.pressed.connect(self.getRootDir)
        self.root_layout.addWidget(rootLabel, 1)
        self.root_layout.addWidget(self.rootInput, 1)

        self.style_layout = QHBoxLayout()
        StyleLabel = QLabel(language["Configs"]["Theme"])
        self.stylePath = ""
        self.styleInput = QPushButton(language["default"])
        self.styleInput.pressed.connect(self.getStyleFile)
        self.style_layout.addWidget(StyleLabel, 1)
        self.style_layout.addWidget(self.styleInput, 1)

        self.buttons = QHBoxLayout()
        ok = QPushButton("ok")
        ok.pressed.connect(self.ok)
        cancel = QPushButton(language["cancel"])
        cancel.pressed.connect(lambda: self.done(0))

        self.buttons.addWidget(ok)
        self.buttons.addWidget(cancel)

        self.VLayout.addWidget(Title, 1)
        self.VLayout.addLayout(self.name_layout, 99)
        self.VLayout.addLayout(self.root_layout, 99)
        self.VLayout.addLayout(self.style_layout, 99)
        self.VLayout.addLayout(self.buttons, 1)

        self.language_path = None

    def ok(self):
        name = self.nameInput.text()
        print(self.language_path, self.stylePath, self.rootPath, name)
        if not (self.language_path and self.rootPath and name): return self.done(0)
        
        self.profile = Profile(name,self.stylePath, self.rootPath, self.language_path, None)
        self.profile.save("")
        self.done(1)

    def getRootDir(self):
        path = QFileDialog.getExistingDirectory(
                    self,
                    self.language["select_path"],
                    ""
                )
        
        if path:
            self.rootPath = path
            self.rootInput.setText(Path(path).name)

    def getStyleFile(self):
        path, _ = QFileDialog.getOpenFileName(
                            self,
                            self.language["choose_style_file"],
                            "",
                            "*.css"
                        )
                
        if path:
            self.stylePath = path
            self.styleInput.setText(Path(path).name)