import os
import json
from pathlib import Path
__all__ = ["load", "load_json", "save", "save_json"]

def load(path: str):
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    return ''

def load_json(path: str):
    if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)

    return {}

def save(path: str, data: str):
     with open(path, "w", encoding="utf-8") as f:
          f.write(data)


def save_json(path: str, data: dict):
     with open(path, "w", encoding="utf-8") as f:
          json.dump(data, f)


def newFile(path: str):    
    f = open(path, "x")
    f.close()

