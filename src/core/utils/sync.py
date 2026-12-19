import socket
import struct
import json
import os
from pathlib import Path

hostname = socket.gethostname()
IPAddr = socket.gethostbyname(hostname)
CHUNK_SIZE = 1024

all = ["getIP", "genPort", "Sync"]

def getIP():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()

def genPort():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind(("0.0.0.0", 0))
    server.listen()

    port = server.getsockname()[1]
    server.close()
    return port


def recv_exactly(sock, size):
    data = b""

    while len(data) < size:
        chunk = sock.recv(size - len(data))

        if not chunk:
            raise ConnectionError("Conexão encerrada")

        data += chunk

    return data

class Server:
    def __init__(self, ip, port):
        self.sock = socket.socket()
        self.ip = ip
        self.port = port
        self.c = None

    def bind(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((self.ip, self.port))
        self.sock.listen(5)
        print("connect")

    def await_accept(self):
        
        self.c, _ = self.sock.accept()

    def sendFile(self, from_, path, root=None):
        if not self.c: return

        file_size = os.path.getsize(path)

        meta_path = path if root is None else os.path.relpath(path, root)
        last_m = Path(path).stat().st_mtime
        metadata = {
            "from": from_,
            "path": meta_path,
            "filesize": file_size,
            "mtime": int(last_m)
        }

        print(metadata)
        metadata = json.dumps(metadata).encode("utf-8")
        print(len(metadata))
        package_size = struct.pack("<I", len(metadata))
        

        self.c.sendall(package_size)

        self.c.sendall(metadata)

        with open(path, "rb") as f:
            while readbytes := f.read(CHUNK_SIZE):
                self.c.sendall(readbytes)

    def await_response(self):
        if not self.c:
            return

        while True:
            data = self.c.recv(len("sucess".encode("utf-8")))
            data_ = data.decode("utf-8")
            if data_ == "sucess":
                print("break")
                break

            if data_ == "fail":
                return "fail"

    def close(self):
        if self.c:
            self.c.close()

        self.sock.close()


class Client:
    def __init__(self, ip, port):
        self.sock = None
        self.ip = ip
        self.port = port

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.connect((self.ip, self.port))

    def recvFile(self, of, path):
        if not self.sock: return
        header_size = self.sock.recv(4)

        if not header_size:
            print("c")
            return 0
        header_size = struct.unpack("<I", header_size)[0]
        print(header_size)

        metadata_bytes = recv_exactly(self.sock, header_size)
        metadata = metadata_bytes.decode("utf-8")
        print("meta",metadata)
        print("meta")
        metadata = json.loads(metadata)

        if metadata["from"] != of:
            print("?")
            self.sock.sendall("sucess".encode("utf-8"))
            return 0

        filesize = metadata["filesize"]
        last_m = metadata["mtime"]
        path_ = os.path.join(path, metadata["path"])

        if os.path.exists(path_):
            path_last_m = Path(path_).stat().st_mtime
            if path_last_m >= last_m:
                recv_exactly(self.sock, filesize)
                return 1

        Path(path_).parent.mkdir(parents=True, exist_ok=True)
        with open(path_, "wb") as f:
            while filesize > 0:
                data = self.sock.recv(CHUNK_SIZE)
                f.write(data)
                filesize -= len(data)

        print(metadata["from"], metadata["path"])
        return 1

    def sucess(self):
        if self.sock:
            self.sock.sendall("sucess".encode("utf-8"))

    def fail(self):
        if self.sock:
            self.sock.sendall("fail".encode("utf-8"))

    def close(self):
        if not self.sock: return

        self.sock.close()




class Sync:
    def __init__(self) -> None:
        self.ip = None
        self.port = None
        self.server = Server(self.ip, self.port)
        self.client = Client(self.ip, self.port)

    def connect(self, ip = IPAddr, port=8001):
        self.ip = ip
        self.port = port
        self.server.ip = self.ip
        self.server.port = self.port
        self.client.ip = self.ip
        self.client.port = self.port

    def send(self,from_, files: list[str], root=None):
        self.server.bind()
        self.server.await_accept()

        for file in files:
            self.server.sendFile(from_, file, root)
            status = self.server.await_response()
            
            if status == "fail":
                print("fail")
                break

        self.server.close()

    def recv(self, of, path):
        print(path)
        self.client.connect()
        while True:
            try:
                d = self.client.recvFile(of, path)

            except Exception as e:
                print(e)
                d = 0

            if d == 0:
                self.client.fail()
                break

            self.client.sucess()
