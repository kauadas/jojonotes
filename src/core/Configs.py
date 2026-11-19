from PySide6.QtWidgets import (QWidget, QDialog, QLabel, QVBoxLayout, QScrollArea, QHBoxLayout, QFileDialog, QLineEdit, QPushButton)
from PySide6.QtCore import Qt

class Configs(QDialog):
    def __init__(self, MainWindow):
        super().__init__()
        self.VLayout = QVBoxLayout(self)
        self.ScrollArea = QScrollArea()
        

        self.scrollcontainer = QWidget()
        self.ScrollArea.setWidget(self.scrollcontainer)
        self.ScrollArea.setWidgetResizable(True)
        self.ScrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)        
        vlayout = QVBoxLayout(self.scrollcontainer)
        Label0 = QLabel("Profile")
    
        vlayout.addWidget(Label0, 1)
        name_profile = QHBoxLayout()
        self.name_label = QLabel("name ")
        self.name_input = QLineEdit()
        self.name_input.setText(MainWindow.Profile.name)
        name_profile.addWidget(self.name_label)
        name_profile.addWidget(self.name_input)
        vlayout.addLayout(name_profile, 2)
        vlayout.addStretch()
    
        self.VLayout.addWidget(self.ScrollArea)
