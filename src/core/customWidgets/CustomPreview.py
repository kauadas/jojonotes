from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEngineScript, QWebEnginePage
from PySide6.QtCore import QObject
from PySide6.QtWebChannel import QWebChannel

from PySide6.QtCore import QFile, QUrl, Slot, Signal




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


from PySide6.QtCore import QObject, Signal, Slot

class Bridge(QObject):
    check = Signal(str, bool)
    redirected = Signal(str)


    @Slot(str, bool)
    def on_marked(self, id: str,check: bool):
        print("Checkbox:",check, "id", id)
        self.check.emit(id,check)

    @Slot(str)
    def on_redirect(self, url: str):
        self.redirected.emit(url)

from PySide6.QtWebEngineCore import QWebEnginePage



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
        self.page().settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        self.page().settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)

        self.loadFinished.connect(lambda : self.page().runJavaScript(
                    "typeof QWebChannel",
                    lambda result: self.reload() if result == "undefined" else None
                ))
        
        



