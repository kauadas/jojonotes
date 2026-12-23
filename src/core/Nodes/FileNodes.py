import re
import os
from pathlib import Path
pattern = r"(?<!!)\[([^\]]+)\]\(<([^)]+)>\)"

def getNodes(path):
    nodes = {}
    root = path
    for dirpath, _, filenames in os.walk(path):
        for filename in filenames:
            if not filename.endswith(".md"):
                continue

            path = str(Path(dirpath) / Path(filename))
            nodes[path] = []
            with open(path) as f:
                data = f.read()
                links = re.findall(pattern, data)
                if links:
                    for link in links:
                        file = link[1]
                        file = str(Path(root) / Path(file))
                        print(file)
                        if file.endswith(".md") and file not in nodes[path]:
                            nodes[path].append(file)
                            
    return nodes

if __name__ == "__main__":
    print(getNodes("/home/kstocker/Documentos/programação/jojonotes/notes"))