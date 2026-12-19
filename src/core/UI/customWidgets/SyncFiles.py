from PySide6.QtWidgets import (QDialog, QLabel, QVBoxLayout,
                                QHBoxLayout, QFileDialog, QLineEdit, QPushButton)
from PySide6.QtCore import Qt
from ...utils.sync import Sync, getIP, genPort
from ...utils.DataClasses import Profile
from ...utils.FileSystem import list_files

sync = Sync()


class SenderDialog(QDialog):
    def __init__(self, language, profile: Profile) -> None:
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.profile = profile
        self.language = language
        self.vlayout = QVBoxLayout(self)
        title = QLabel(text=language.get("senderDialog", default="sender: set the ip and port in the receiver."))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ip = QLabel("IP: "+getIP())
        ip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.port = genPort()
        port = QLabel("Port: " + str(self.port))
        port.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.vlayout.addWidget(title)
        self.vlayout.addWidget(ip)
        self.vlayout.addWidget(port)

        send = QPushButton(language.get("send",default="send"))
        send.pressed.connect(self.send)
        self.vlayout.addWidget(send)

    def send(self):
        rootPath = self.profile.root
        files = list_files(rootPath)
        filtered_files = []
        for file in files:
                 if not file.endswith("profile.json"):
                      filtered_files.append(file)

        sync.connect(port=self.port)
        sync.send(self.profile.name, filtered_files, rootPath)
        self.done(1)


class ReceiveDialog(QDialog):
    def __init__(self, language, profile: Profile) -> None:
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.profile = profile
        self.language = language
        self.vlayout = QVBoxLayout(self)
        title = QLabel(text=language.get("ReceiveDialog", default="Receiver: set the sender ip and port above."))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.ip = QLineEdit(getIP())
        self.port = QLineEdit("8000")
        self.vlayout.addWidget(title)
        self.vlayout.addWidget(self.ip)
        self.vlayout.addWidget(self.port)

        receive = QPushButton(language.get("receive",default="receive"))
        receive.pressed.connect(self.receive)
        self.vlayout.addWidget(receive)
        

    def receive(self):
        rootPath = self.profile.root
        ip = self.ip.text()
        port = int(self.port.text())
        sync.connect(ip, port)
        sync.recv(self.profile.name, rootPath)
        self.done(1)


class SyncOptions(QDialog):
    def __init__(self,language, profile: Profile) -> None:
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.profile = profile
        self.language = language
        self.vlayout = QVBoxLayout(self)
        self.buttons = QHBoxLayout()
        sender = QPushButton(language.get("sendFiles", default="send files"))
        sender.pressed.connect(self.setSender)
        receiver = QPushButton(language.get("recvFiles", default="receive files"))
        receiver.pressed.connect(self.setReceiver)

        self.vlayout.addWidget(sender)
        self.vlayout.addWidget(receiver)

    def setSender(self):
        SenderDialog(self.language, self.profile).exec()
        self.done(1)

    def setReceiver(self):
        ReceiveDialog(self.language, self.profile).exec()
        self.done(1)