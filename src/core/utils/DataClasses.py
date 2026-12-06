import json
from .Style import Style

__all__ = ["Profile"]

class Profile:
    def __init__(self, name: str, style: str, rootPath: str, language: str, lastFile: str | None = None):
        self.name = name
        self.style = style
        self.root = rootPath
        self.last_file = lastFile
        self.language = language

    @classmethod
    def load(cls, file: str) -> Profile:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)

        name = data.get("name", "no name")
        style = data.get("style")
        root = data.get("root")
        last_file = data.get("last_file")
        language = data.get("language")

        return cls(name, style, root,language, last_file)

    def save(self, file: str):
        file = file or self.root+"/profile.json"
        print(file)
        data = {
            "name": self.name,
            "style": self.style,
            "root": self.root,
            "last_file": self.last_file,
            "language": self.language
        }
        with open(file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def resolveStyle(self):
        with open(self.style if self.style else "default.css", encoding="utf-8") as f:
            return Style(f.read())
