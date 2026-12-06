import re

interface_pattern = r"(?s)/\*\s*interface\s*\*/(.+?)/\*\s*interface\s*\*/"
preview_pattern = r"(?s)/\*\s*preview\s*\*/(.+?)/\*\s*preview\s*\*/"

__all__ = ["Style"]

class Style:
    def __init__(self, data):
        self.full_style = data
        self.interface = re.findall(interface_pattern, data)[0]
        self.preview = re.findall(preview_pattern, data)[0]



if __name__ == "__main__":
    with open("/home/kstocker/Documentos/programação/jojonotes/src/default.css") as f:
        style = Style(f.read())

    print("ok" if style.interface else "false")
    print("ok" if style.preview else "false")