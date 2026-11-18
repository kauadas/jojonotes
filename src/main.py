from PySide6.QtWidgets import QApplication
from core.MainWindow import MainWindow
from core.ProfileCreator import ProfileCreator
from core.DataClasses import Profile

import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))




if __name__ == "__main__":
    app = QApplication([])
    
    dirs = os.listdir(os.getcwd())

    if "lastState.json" not in dirs:
        pc = ProfileCreator()
        done = pc.exec()
        profile = pc.profile
        profile.save("lastState.json")
        profile.save(profile.root+"/profile.json")

    else:
        profile = Profile.load("lastState.json")

    print(profile.root)

    
    with open(profile.style if profile.style else "default.css", encoding="utf-8") as f:
        app.setStyleSheet(f.read())
        f.close()

    window = MainWindow()
    window.mdeditor.set_root_path(profile.root)
    window.mdeditor.styleMD = app.styleSheet()
    window.mdeditor.update_markdown()
    window.show()

    app.exec()
    profile.save("lastState.json")
    profile.save(profile.root+"/profile.json")

