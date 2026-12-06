from .FileSystem import load_json

__all__ = ["Language"]

class Language:
    def __init__(self, path):
        self.data = load_json(path)

    def get(self, key: str, category: str | None = None, default: str = ""):
        if category is not None and category in self.data:
            if key in self.data[category]:
                return self.data[category][key]

        elif key in self.data:
            return self.data[key]

        else:
            return default
