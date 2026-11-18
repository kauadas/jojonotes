import json

class Profile:
    def __init__(self, name: str, style: str, rootPath: str):
        self.name = name
        self.style = style
        self.root = rootPath

    @classmethod
    def load(cls, file: str) -> Profile:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)

        name = data.get("name", "no name")
        style = data.get("style")
        root = data.get("root")

        return cls(name, style, root)

    def save(self, file: str):
        data = {
            "name": self.name,
            "style": self.style,
            "root": self.root
        }
        with open(file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

