from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEngineScript
from PySide6.QtCore import QObject, QUrl
from PySide6.QtWebChannel import QWebChannel

from PySide6.QtCore import QFile, Slot, Signal


__all__ = ["MarkdownPreview"]

def get_webchannel_js():
    file = QFile(":/qtwebchannel/qwebchannel.js")

    if not file.open(QFile.OpenModeFlag.ReadOnly):
        raise RuntimeError("Não foi possível carregar qwebchannel.js")

    js = bytes(file.readAll()).decode("utf-8")
    file.close()

    script = QWebEngineScript()
    script.setSourceCode(js)
    script.setName("load_webChannel")
    script.setInjectionPoint(
        QWebEngineScript.InjectionPoint.DocumentCreation
    )
    script.setWorldId(
        QWebEngineScript.ScriptWorldId.MainWorld
    )

    return script

def get_js():
    with open("core/customWidgets/JS_Scripts/WebChannel.js") as f:
        data = f.read()
        f.close()

    script = QWebEngineScript()
    script.setSourceCode(data)
    script.setName("load_JS")
    script.setInjectionPoint(
        QWebEngineScript.InjectionPoint.DocumentReady
    )
    script.setWorldId(
        QWebEngineScript.ScriptWorldId.MainWorld
    )

    return script

class Bridge(QObject):
    check = Signal(str, bool)
    redirected = Signal(str)

    @Slot(str, bool)
    def onMarked(self, id: str,check: bool):
        print("Checkbox:",check, "id", id)
        self.check.emit(id,check)

    @Slot(str)
    def onRedirect(self, url: str):
        self.redirected.emit(url)

class MarkdownPreview(QWebEngineView):
    def __init__(self):
        super().__init__()
        self.channel = QWebChannel(self.page())
        self.bridge = Bridge()
        self.channel.registerObject("bridge", self.bridge)
        self.page().setWebChannel(self.channel)
        
        script = get_webchannel_js()
        self.page().scripts().insert(script)
        script2 = get_js()
        self.page().scripts().insert(script2)
        settings = self.page().settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)

        self.loadFinished.connect(lambda : self.page().runJavaScript(
                    "typeof QWebChannel",
                    lambda result: self.reload() if result == "undefined" else None
                ))
