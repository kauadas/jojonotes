from PySide6.QtWidgets import QApplication
from core.MainWindow import MainWindow
from core.ProfileCreator import ProfileCreator
from core.DataClasses import Profile
import sys
import os

EXECUTABLE_PATH = os.path.dirname(sys.executable)


LAST_STATE = EXECUTABLE_PATH+"/lastState.json" if getattr(sys, 'frozen', False) else "lastState.json"

os.chdir(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    sys.argv.append("--disable-web-security")
    app = QApplication(sys.argv)

    if not os.path.isfile(LAST_STATE):
        pc = ProfileCreator()
        done = pc.exec()
        profile = pc.profile
        profile.save(LAST_STATE)
        profile.save(profile.root+"/profile.json")
    else:
        profile = Profile.load(LAST_STATE)

    window = MainWindow(app)
    window.updateProfile(profile)
    window.show()

    app.exec()
    if window.mdeditor.actualPath:
        profile.last_file = window.mdeditor.actualPath
    profile.save(LAST_STATE)
    profile.save(profile.root+"/profile.json")
    window.nodeCanvas.save()

