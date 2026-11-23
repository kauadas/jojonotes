from PySide6.QtWidgets import QApplication
from core.MainWindow import MainWindow
from core.ProfileCreator import ProfileCreator
from core.DataClasses import Profile
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    sys.argv.append("--disable-web-security")
    app = QApplication(sys.argv)
    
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

    window = MainWindow(app)
    window.updateProfile(profile)
    window.show()

    
    app.exec()
    if window.mdeditor.actualPath:
        profile.last_file = window.mdeditor.actualPath
    profile.save("lastState.json")
    profile.save(profile.root+"/profile.json")
    window.nodeCanvas.save()

