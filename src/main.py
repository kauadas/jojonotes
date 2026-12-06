from PySide6.QtWidgets import QApplication
from core.MainWindow import MainWindow
from core.ProfileCreator import ProfileCreator, LanguageSelect
from core.utils.DataClasses import Profile
from core.utils.Paths import *
from core.utils.i18n import Language
from core.utils.FileSystem import load_json
import sys
import os
import json



LAST_STATE = get_last_state()

os.chdir(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    app = QApplication(sys.argv)

    if not os.path.isfile(LAST_STATE):
        ls = LanguageSelect("./")
        if ls.file:
            with open(ls.file, encoding="utf-8") as f:
                language = json.load(f)

        pc = ProfileCreator(language)
        pc.language_path = ls.file
        done = pc.exec()

        profile = pc.profile
        profile.save(LAST_STATE)
        profile.save(get_profile_json(profile))
    else:
        profile = Profile.load(LAST_STATE)
        language = Language(profile.language)

    window = MainWindow(app, language)
    window.updateProfile(profile)
    window.show()

    app.exec()
    if window.mdeditor.actualPath:
        profile.last_file = window.mdeditor.actualPath

    if window.Profile:
        window.Profile.save(LAST_STATE)
        window.Profile.save("")
        
    window.nodeCanvas.save()

