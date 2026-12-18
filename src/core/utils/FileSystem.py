import os
import json
from pathlib import Path
__all__ = ["read_file", "load_json", "write_file", "save_json", "newFile", "get_unique_name", "list_files"]

def read_file(path: str):
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    return ''

def load_json(path: str):
    if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)

    return {}

def write_file(path: str, data: str):
     with open(path, "w", encoding="utf-8") as f:
          f.write(data)


def save_json(path: str, data: dict):
     with open(path, "w", encoding="utf-8") as f:
          json.dump(data, f)


def newFile(path: str):  
    if not os.path.isfile(path):
        f = open(path, "x")
        f.close()

def get_unique_name(dir, file):
    dest_path = os.path.join(dir, file)
    if not os.path.exists(dest_path):
        return dest_path

    name, ext = os.path.splitext(file)
    counter = 2
    while os.path.exists(dest_path):
        suffix = counter
        dest_path = os.path.join(dir, f"{name} - {suffix}{ext}")
        counter += 1

    return dest_path


def list_files(path):
    paths = []
    for dirpath, _, filenames in os.walk(path):
         for filename in filenames:
            paths.append(os.path.join(dirpath, filename))

    return paths