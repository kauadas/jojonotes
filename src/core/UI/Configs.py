from PySide6.QtWidgets import (QWidget, QDialog, QLabel, QVBoxLayout, QScrollArea,
                                QHBoxLayout, QFileDialog, QLineEdit, QPushButton)
from PySide6.QtCore import Qt
from pathlib import Path
from ..utils.DataClasses import Profile
from .customWidgets.ProfileCreator import ProfileCreator
from .customWidgets.SyncFiles import SyncOptions

__all__ = ["Configs"]

class Configs(QDialog):
    def __init__(self, MainWindow, language):
        super().__init__()
        self.VLayout = QVBoxLayout(self)
        self.ScrollArea = QScrollArea()
        self.mainWindow = MainWindow
        self.language = language

        self.scrollcontainer = QWidget()
        self.ScrollArea.setWidget(self.scrollcontainer)
        self.ScrollArea.setWidgetResizable(True)
        self.ScrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)        
        vlayout = QVBoxLayout(self.scrollcontainer)
        ProfileTitle = QLabel(self.language.get("ProfileTitle", "Configs", "Profile"))
        ProfileTitle.setMaximumHeight(100)
    
        vlayout.addWidget(ProfileTitle, 1)
        name_profile = QHBoxLayout()
        self.name_label = QLabel(self.language.get("ProfileName", "Configs", "Profile name:")) 
        self.name_input = QLineEdit()
        self.name_input.setText(MainWindow.Profile.name)
        name_profile.addWidget(self.name_label)
        name_profile.addWidget(self.name_input)

        self.changeProfile_layout = QHBoxLayout()
        self.InputProfile = QPushButton(self.language.get("ChangeProfile", "Configs", "Change Profile"))
        self.InputProfile.pressed.connect(self.get_profile)
        self.changeProfile_layout.addWidget(self.InputProfile, 1)

        self.InputNewProfile = QPushButton(self.language.get("NewProfile", "Configs", "Create a new profile"))
        self.InputNewProfile.pressed.connect(self.new_profile)
        self.changeProfile_layout.addWidget(self.InputNewProfile, 1)

        self.root_layout = QHBoxLayout()
        Pathlabel = QLabel(self.language.get("ProfilePath", "Configs", "get a ProfilePath"))
        self.rootPath = ""
        self.PathInput = QPushButton(Path(MainWindow.Profile.root).name)
        self.PathInput.pressed.connect(self.get_root_dir)
        self.root_layout.addWidget(Pathlabel, 1)
        self.root_layout.addWidget(self.PathInput, 1)

        self.style_layout = QHBoxLayout()
        Themelabel = QLabel(self.language.get("Theme", "Configs", "theme"))
        self.stylePath = ""
        self.ThemeInput = QPushButton(Path(MainWindow.Profile.style).name if MainWindow.Profile.style else self.language.get("default", default="default"))
        self.ThemeInput.pressed.connect(self.get_style_file)
        self.style_layout.addWidget(Themelabel, 1)
        self.style_layout.addWidget(self.ThemeInput, 1)

        self.sync_layout = QHBoxLayout()
        self.SyncInput = QPushButton(self.language.get("Sync", default="Sync files"))
        self.SyncInput.pressed.connect(self.init_sync)
        self.sync_layout.addWidget(self.SyncInput, 1)

        vlayout.addLayout(name_profile, 2)
        vlayout.addLayout(self.changeProfile_layout)
        vlayout.addLayout(self.root_layout, 2)
        vlayout.addLayout(self.style_layout, 2)
        vlayout.addLayout(self.sync_layout)
        vlayout.addStretch()
    
        self.VLayout.addWidget(self.ScrollArea)
        self.buttons = QHBoxLayout()
        ok = QPushButton("ok")
        ok.pressed.connect(self.ok)
        cancel = QPushButton(self.language.get("cancel"))
        cancel.pressed.connect(lambda: self.done(0))

        self.buttons.addWidget(ok)
        self.buttons.addWidget(cancel)

        self.VLayout.addLayout(self.buttons)
    def get_root_dir(self):
        path = QFileDialog.getExistingDirectory(
                    self,
                    self.language.get("select_path", default="select a path"),
                    str(Path.home())
                )
                
        if path:
            self.mainWindow.Profile.root = path
            self.PathInput.setText(Path(path).name)

    def get_style_file(self):
            path, _ = QFileDialog.getOpenFileName(
                        self,
                        self.language.get("choose_style_file", default="choose a style file"),
                        str(Path.home()),
                        "*.css"
                    )
                    
            if path:
                self.mainWindow.Profile.style = path
                self.ThemeInput.setText(Path(path).name)

    def get_profile(self):
                path, _ = QFileDialog.getOpenFileName(
                    self,
                    self.language.get("select_profile", default="select profile.json"),
                    str(Path.home()),
                    "profile.json"
                )
                        
                if path:
                    print(path)
                    profile = Profile.load(path)
                    self.mainWindow.updateProfile(profile)
                    self.done(1)

    def new_profile(self):
         pc = ProfileCreator(self.language)
         pc.language_path = self.mainWindow.Profile.language
         done = pc.exec()
         if pc.profile:
            self.mainWindow.updateProfile(pc.profile)
            self.done(1)

    def init_sync(self):
         SyncOptions(self.language, self.mainWindow.Profile).exec()

    def ok(self):
         self.mainWindow.updateProfile()
         self.done(1)

