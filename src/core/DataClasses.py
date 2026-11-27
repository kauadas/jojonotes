import json

__all__ = ["Profile"]

class Profile:
    def __init__(self, name: str, style: str, rootPath: str, lastFile: str | None = None, language: str):
        self.name = name
        self.style = style
        self.root = rootPath
        self.last_file = lastFile
        self.language = 

    @classmethod
    def load(cls, file: str) -> Profile:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)

        name = data.get("name", "no name")
        style = data.get("style")
        root = data.get("root")
        last_file = data.get("last_file")
        language = data.get("language")

        return cls(name, style, root, last_file, language)

    def save(self, file: str):
        data = {
            "name": self.name,
            "style": self.style,
            "root": self.root,
            "last_file": self.last_file
        }
        with open(file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

