from PySide6.QtWidgets import (QWidget, QDialog, QLabel, QVBoxLayout, QScrollArea, QHBoxLayout, QFileDialog, QLineEdit, QPushButton)
from PySide6.QtCore import Qt
from pathlib import Path
from .DataClasses import Profile

__all__ = ["Configs"]

class Configs(QDialog):
    def __init__(self, MainWindow):
        super().__init__()
        self.VLayout = QVBoxLayout(self)
        self.ScrollArea = QScrollArea()
        self.mainWindow = MainWindow

        self.scrollcontainer = QWidget()
        self.ScrollArea.setWidget(self.scrollcontainer)
        self.ScrollArea.setWidgetResizable(True)
        self.ScrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)        
        vlayout = QVBoxLayout(self.scrollcontainer)
        ProfileTitle = QLabel("Profile")
        ProfileTitle.setMaximumHeight(100)
    
        vlayout.addWidget(ProfileTitle, 1)
        name_profile = QHBoxLayout()
        self.name_label = QLabel("name ")
        self.name_input = QLineEdit()
        self.name_input.setText(MainWindow.Profile.name)
        name_profile.addWidget(self.name_label)
        name_profile.addWidget(self.name_input)

        self.changeProfile_layout = QHBoxLayout()
        self.InputProfile = QPushButton("trocar Perfil")
        self.InputProfile.pressed.connect(self.get_profile)
        self.changeProfile_layout.addWidget(self.InputProfile, 1)

        self.root_layout = QHBoxLayout()
        label2 = QLabel("Pasta do Perfil: ")
        self.rootPath = ""
        self.Input2 = QPushButton(Path(MainWindow.Profile.root).name)
        self.Input2.pressed.connect(self.get_root_dir)
        self.root_layout.addWidget(label2, 1)
        self.root_layout.addWidget(self.Input2, 1)

        self.style_layout = QHBoxLayout()
        label3 = QLabel("Tema: ")
        self.stylePath = ""
        self.Input3 = QPushButton(Path(MainWindow.Profile.style).name if MainWindow.Profile.style else "Padrão.")
        self.Input3.pressed.connect(self.get_style_file)
        self.style_layout.addWidget(label3, 1)
        self.style_layout.addWidget(self.Input3, 1)


        vlayout.addLayout(name_profile, 2)
        vlayout.addLayout(self.changeProfile_layout)
        vlayout.addLayout(self.root_layout, 2)
        vlayout.addLayout(self.style_layout, 2)
        vlayout.addStretch()
    
        self.VLayout.addWidget(self.ScrollArea)
        self.buttons = QHBoxLayout()
        ok = QPushButton("ok")
        ok.pressed.connect(self.ok)
        cancel = QPushButton("cancel")
        cancel.pressed.connect(lambda: self.done(0))

        self.buttons.addWidget(ok)
        self.buttons.addWidget(cancel)

        self.VLayout.addLayout(self.buttons)
    def get_root_dir(self):
        path = QFileDialog.getExistingDirectory(
                            self,
                            "Selecione uma pasta",
                            ""
                        )
                
        if path:
            self.mainWindow.Profile.root = path
            self.Input2.setText(Path(path).name)

    def get_style_file(self):
            path, _ = QFileDialog.getOpenFileName(
                                self,
                                "Selecione um arquivo de estilo",
                                "",
                                "*.css"
                            )
                    
            if path:
                self.mainWindow.Profile.style = path
                self.Input3.setText(Path(path).name)

    def get_profile(self):
                path, _ = QFileDialog.getOpenFileName(
                                    self,
                                    "Selecione um profile.json",
                                    "",
                                    "profile.json"
                                )
                        
                if path:

                    print(path)
                    profile = Profile.load(path)
                    self.mainWindow.updateProfile(profile)
                    self.done(1)

    def ok(self):
         self.mainWindow.updateProfile()
         self.done(1)
         