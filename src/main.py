from PySide6.QtWidgets import QApplication
from core.MainWindow import MainWindow
from core.ProfileCreator import ProfileCreator, LanguageSelect
from core.DataClasses import Profile
import sys
import os
import json

EXECUTABLE_PATH = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else "."


LAST_STATE = EXECUTABLE_PATH+"/lastState.json"

os.chdir(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    sys.argv.append("--disable-web-security")
    app = QApplication(sys.argv)

    if not os.path.isfile(LAST_STATE):
        ls = LanguageSelect(EXECUTABLE_PATH)
        if ls.file:
            with open(ls.file, encoding="utf-8") as f:
                language = json.load(f)
        pc = ProfileCreator(language)
        pc.language_path = ls.file
        done = pc.exec()
        profile = pc.profile
        profile.save(LAST_STATE)
        profile.save(profile.root+"/profile.json")
    else:
        profile = Profile.load(LAST_STATE)
        with open(profile.language, encoding="utf-8") as f:
                        language = json.load(f)

    window = MainWindow(app, language)
    window.updateProfile(profile)
    window.show()

    app.exec()
    if window.mdeditor.actualPath:
        profile.last_file = window.mdeditor.actualPath
    profile.save(LAST_STATE)
    profile.save(profile.root+"/profile.json")
    window.nodeCanvas.save()

