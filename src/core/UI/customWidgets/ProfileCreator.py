from PySide6.QtWidgets import (QDialog, QFileDialog, QLineEdit, QLabel,
                                QVBoxLayout, QHBoxLayout, QPushButton,
                                QInputDialog)
from PySide6.QtCore import Qt

from pathlib import Path
from ...utils.DataClasses import Profile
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
    def __init__(self, language):
        super().__init__()
        self.VLayout = QVBoxLayout(self)

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self.language = language

        Title = QLabel(language.get("Title", "ProfileCreator", "Title"))

        self.name_layout = QHBoxLayout()
        name = QLabel(language.get("ProfileName", "Configs", "Name"))
        self.nameInput = QLineEdit()
        self.name_layout.addWidget(name, 1)
        self.name_layout.addWidget(self.nameInput, 1)

        self.root_layout = QHBoxLayout()
        rootLabel = QLabel(language.get("ProfilePath", "Configs", "Profile path"))
        self.rootPath = ""
        self.rootInput = QPushButton(language.get("select_path", default="select a dir."))
        self.rootInput.pressed.connect(self.getRootDir)
        self.root_layout.addWidget(rootLabel, 1)
        self.root_layout.addWidget(self.rootInput, 1)

        self.style_layout = QHBoxLayout()
        StyleLabel = QLabel(language.get("Theme", "Configs", "Theme"))
        self.stylePath = ""
        self.styleInput = QPushButton(language.get("default", default="default"))
        self.styleInput.pressed.connect(self.getStyleFile)
        self.style_layout.addWidget(StyleLabel, 1)
        self.style_layout.addWidget(self.styleInput, 1)

        self.buttons = QHBoxLayout()
        ok = QPushButton("ok")
        ok.pressed.connect(self.ok)
        cancel = QPushButton(language.get("cancel", default="cancel"))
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
                    self.language.get("select_path", default="select a path"),
                    str(Path.home())
                )
        
        if path:
            self.rootPath = path
            self.rootInput.setText(Path(path).name)

    def getStyleFile(self):
        path, _ = QFileDialog.getOpenFileName(
                            self,
                            self.language.get("choose_style_file", default="select a style file"),
                            str(Path.home()),
                            "*.css"
                        )
                
        if path:
            self.stylePath = path
            self.styleInput.setText(Path(path).name)