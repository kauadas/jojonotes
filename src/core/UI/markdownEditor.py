from PySide6.QtWidgets import (
    QPlainTextEdit,
    QHBoxLayout,
    QLineEdit,
    QVBoxLayout,
    QSplitter,
    QWidget,
    QTabWidget,
    QLabel,
    QToolBar,
    QFileDialog,
    QPushButton,
    QMessageBox)

from PySide6.QtCore import (
    QSize,
    QRect,
    Qt, 
    QUrl, 
    Signal,
    QTimer
    )
from PySide6.QtGui import (
    QColor,
    QPainter,
    QKeySequence,
    QAction,
    QTextCursor,
    QWheelEvent)

from .customWidgets.ConverterMd import converter
from .customWidgets.TreeFileView import TreeFileView
from .customWidgets.CustomPreview import MarkdownPreview

from ..utils.FileSystem import *

from pathlib import Path
import re
import os

__all__ = ["MarkdownEditor"]


LINE_NUMBER_BG = QColor("#21222c")
LINE_NUMBER_FG = QColor("#6272a4")

class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.lineNumberAreaWidth(), 0)

    def paintEvent(self, event):
        self.editor.lineNumberAreaPaintEvent(event)

class customTextEdit(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        self.line_number_area = LineNumberArea(self)
        self.blockCountChanged.connect(self.update_linear_number_area_width)
        self.updateRequest.connect(self.update_linear_number_area)
        self.update_linear_number_area_width(0)

    def line_number_area_width(self):
        digits = 1
        max_blocks = max(1, self.blockCount())
        while max_blocks >= 10:
            max_blocks //= 10
            digits += 1

        space = 3 + self.fontMetrics().horizontalAdvance("9") * digits
        return space

    def update_linear_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_linear_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)

        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        
        if rect.contains(self.viewport().rect()):
            self.update_linear_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def wheelEvent(self, e: QWheelEvent) -> None:
        if e.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if e.angleDelta().y() > 0:
                self.zoomIn(1)
            else:
                self.zoomIn(-1)

        else:
            return super().wheelEvent(e)

    def lineNumberAreaPaintEvent(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), LINE_NUMBER_BG)

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(LINE_NUMBER_FG)
                painter.drawText(
                    0, top, self.line_number_area.width() - 2, self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight, number
                )

            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            block_number += 1

class ToolBar(QToolBar):
    def __init__(self, textEditor: MarkdownEditor, language):
        super().__init__()
        self.textEditor = textEditor
        self.setMovable(False)
        self.setObjectName("MDToolBar")

        def add(text, function, shortcut=None):
            action = QAction(language.get(text, "MDToolBar", text), textEditor)
            action.triggered.connect(function)
            if shortcut:
                action.setShortcut(shortcut)

            self.addAction(action)

        add("new_note", self.textEditor.document.new)
        add("save", self.textEditor.document.save, QKeySequence.StandardKey.Save)
        add("save_as", self.textEditor.document.save_as, QKeySequence.StandardKey.SaveAs)
        self.addSeparator()
        add("Header", lambda: self.textEditor.wrap_selection("#", "", placeholder="HEADER"),
            QKeySequence("ctrl+H"))
        add("List", lambda: self.textEditor.wrap_selection("- ", "", placeholder="list"))
        add("Bold", lambda: self.textEditor.wrap_selection("**", placeholder="BOLD"), 
            QKeySequence("ctrl+B"))
        add("Italic", lambda: self.textEditor.wrap_selection("*", placeholder="text"))
        add("Code", lambda: self.textEditor.wrap_selection("```", placeholder="code"))
        add("Math", lambda: self.textEditor.wrap_selection("$", placeholder="x^2"))
        add("Checklist", lambda: self.textEditor.wrap_selection("- [ ] ", "", placeholder="checklist"))
        add("Linkfile", lambda: self.textEditor.wrap_selection("[", "](url)", placeholder="text"))
        add("Find", self.textEditor.findReplaceBar.toggle, QKeySequence("ctrl+F"))
class FindReplaceBar(QToolBar):
    def __init__(self, editor: MarkdownEditor, language):
        super().__init__()
        self.editor = editor
        widget = QWidget()
        hlayout = QHBoxLayout(widget)
        vBarsLayout = QVBoxLayout()
        vButtonsLayout = QVBoxLayout()
        self.last_word = None
        self.Findindex = 0

        self.findInput = QLineEdit(placeholderText=language.get("FindInput", "MDEditor", "Text to find"))
        vBarsLayout.addWidget(self.findInput)
        self.replaceInput = QLineEdit(placeholderText=language.get("ReplaceInput", "MDEditor", "Replace by"))
        vBarsLayout.addWidget(self.replaceInput)
        hlayout.addLayout(vBarsLayout)
        self.addWidget(widget)
        
        replaceOnce = QPushButton(language.get("ReplaceOnce", "MDEditor", "Replace Once"))
        replaceOnce.clicked.connect(lambda : self.replace(False))
        vButtonsLayout.addWidget(replaceOnce)
        replaceAll = QPushButton(language.get("ReplaceAll", "MDEditor", "Replace All"))
        replaceAll.clicked.connect(self.replace)
        vButtonsLayout.addWidget(replaceAll)
        findButton = QPushButton(language.get("FindButton", "MDEditor", "find"))
        findButton.clicked.connect(self.find)
        vButtonsLayout.addWidget(findButton)
        hlayout.addLayout(vButtonsLayout)

        self.setHidden(True)

    def toggle(self):
        cursor = self.editor.texteditor.textCursor()
        
        self.setHidden(not self.isHidden())


        selected = cursor.selectedText().replace("\u2029", "\n")
        if selected:
            self.findInput.setText(selected)


    def replace(self, all=True):
        text = self.editor.texteditor.toPlainText()
        find = self.findInput.text()
        replace = self.replaceInput.text()

        new_text = re.sub(find, replace, text) if all else re.sub(find, replace, text, count=1)

        self.editor.texteditor.setPlainText(new_text)
        self.editor.texteditor.document().setModified(True)

    def find(self):
        complete_text = self.editor.texteditor.toPlainText()
        text = self.findInput.text()
        finds =  list(re.finditer(re.escape(text), complete_text))

        if text != self.last_word:
            self.last_word = text
            self.index = 0

        index = finds[self.index]
        self.editor.moveTo(index.start(), index.end())
        self.index += 1
        self.index %= len(finds)

class DocumentFile:
    def __init__(self, MDEditor):
        self.MDEditor = MDEditor

    def save(self, path = None):
        path = path or self.MDEditor.actualPath
        if path:

            write_file(path, self.MDEditor.texteditor.toPlainText())
            self.MDEditor.actualPath = path
            self.MDEditor.selectPath(path)
            self.MDEditor.texteditor.document().setModified(False)
            self.MDEditor.updatePathLabel()
            self.MDEditor.Saved.emit()

        else:
            self.save_as()

        

    def save_as(self, path = ""):
        file, _ = QFileDialog.getSaveFileName(
            self.MDEditor,
            self.MDEditor.language.get("save_as", default="save as"), 
            path or self.MDEditor.RootPath, "*.md")

        if file:
            if not file.endswith(".md"):
                file = file+".md"

            self.save(file)

    def new(self):
        path = self.MDEditor.RootPath
        filename = self.MDEditor.language.get("newNote")+".md"
        dest_path = get_unique_name(path, filename)
        newFile(dest_path)
    
    def load(self, path):
        if self.MDEditor.texteditor.document().isModified():
            reply = QMessageBox.warning(self.MDEditor, "", self.MDEditor.language.get("SaveWarning", default="file don't saved, do you want to continue?"),
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Save | QMessageBox.StandardButton.No,
                                                     QMessageBox.StandardButton.No)

            if reply == QMessageBox.StandardButton.No:
                return

            elif reply == QMessageBox.StandardButton.Save:
                self.save()

        if path and os.path.isfile(path):
            self.MDEditor.actualPath = path
            data = read_file(path)
            self.MDEditor.texteditor.setPlainText(data)
            self.MDEditor.texteditor.document().setModified(False)
            self.MDEditor.selectPath(path)

        elif not path:
            self.MDEditor.actualPath = ""
            self.MDEditor.texteditor.setPlainText("")
            self.MDEditor.texteditor.document().setModified(False)
            

class MarkdownEditor(QWidget):
    Saved = Signal()
    def __init__(self, language):
        super().__init__()
        self.hlayout = QHBoxLayout(self)
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.hlayout.addWidget(self.splitter)
        self.right = QWidget()
        self.vlayout = QVBoxLayout(self.right)

        self.vlayout.setContentsMargins(0,0,0,0)
        self.vlayout.setSpacing(9)

        self.language = language
        self.RootPath = ""
        self.document = DocumentFile(self)
        self.actualPath = ""
        self.styleMD = ""
        self.clock = QTimer(self)
        self.clock.setInterval(300)
        self.clock.timeout.connect(self.renderMarkdown)
        self.clock.setSingleShot(True)

        self.pathLabel = QLabel("**")
        self.pathLabel.setObjectName("MDPathLabel")
        self.pathLabel.setProperty("modified", "blank")
        self.vlayout.addWidget(self.pathLabel, 1)

        self.findReplaceBar = FindReplaceBar(self, language)
        self.toolbar = ToolBar(self, language)
        self.vlayout.addWidget(self.toolbar, 1)
        self.vlayout.addWidget(self.findReplaceBar, 10)
        
        self.fileSystemView = TreeFileView(language)
        self.fileSystemView.setMinimumWidth(190)
        
        self.fileSystemView.context_menu_options = {
            f"{language.get("load", default="load")}": lambda: self.document.load(self.fileSystemView.getFile()),
            f"{language.get("save", default="save")}": lambda: self.document.save_as(self.fileSystemView.getFile()),
            f"{language.get("link_file", "MDEditor", "link file")}": self.linkFile
        }

        self.fileSystemView.tree.doubleClicked.connect(lambda: self.document.load(self.fileSystemView.getFile()))
        self.splitter.addWidget(self.fileSystemView)

        self.EditorPreview = QTabWidget()
       
        self.texteditor = customTextEdit()
        self.texteditor.textChanged.connect(self.OnTextChange)
        self.texteditor.textChanged.connect(self.updatePathLabel)

        self.texteditor.document().modificationChanged.connect(
        self.updatePathLabel)

        self.preview = MarkdownPreview()
        self.preview.bridge.redirected.connect(self.onRedirect)
        self.preview.bridge.check.connect(self.onChecklistChanged)
        self.renderMarkdown()

        self.EditorPreview.addTab(self.texteditor, self.language.get("Editor", "MDEditor", "Editor"))
        self.EditorPreview.addTab(self.preview, self.language.get("Preview", "MDEditor", "Preview"))
        
        self.vlayout.addWidget(self.EditorPreview, 90)
        self.right.setLayout(self.vlayout)
        self.splitter.addWidget(self.right)

        self.splitter.setSizes([240, 900])

    def OnTextChange(self):
        self.clock.start()

    def set_root_path(self, path: str):        
        self.RootPath = path
        self.fileSystemView.setPath(path)
        self.fileSystemView.model.setRootPath(path)
        self.fileSystemView.RootPath = path

    def renderMarkdown(self):
        print("ok")
        plain_text = self.texteditor.toPlainText()
        convert = converter(plain_text, self.styleMD)
        basedir = (
            Path(self.actualPath).parent
            if self.actualPath
            else (Path(self.RootPath) if self.RootPath else Path.home())
        )

        self.preview.setHtml(convert, QUrl.fromLocalFile(basedir))

    def updatePathLabel(self):
        modified = self.texteditor.document().isModified()
        if self.actualPath and modified:
            self.pathLabel.setText("*"+self.actualPath.replace(str(self.RootPath), ""))
            self.pathLabel.setProperty("modified", "true")
        elif self.actualPath and not modified:
            self.pathLabel.setText(self.actualPath.replace(str(self.RootPath), ""))
            self.pathLabel.setProperty("modified", "false")
        else:
            self.pathLabel.setText(self.language.get("BlankNote", "MDEditor", "blank note"))
            self.pathLabel.setProperty("modified", "blank")

        self.pathLabel.style().unpolish(self.pathLabel)
        self.pathLabel.style().polish(self.pathLabel)

    def selectPath(self, path):
        self.updatePathLabel()
        self.fileSystemView.tree.setCurrentIndex(self.fileSystemView.model.index(path))

    def linkFile(self):
        path = self.fileSystemView.getFile()
        if path:
            name = Path(path).name.split(".")[0]
            path = os.path.relpath(path, self.RootPath)
            self.wrap_selection("[", f"](<{path}>)", name)
            self.texteditor.setFocus()

    def onChecklistChanged(self,id, state):
        line = int(id.replace("CB", ""))
        block = self.texteditor.document().findBlockByNumber(line)
        if not block.isValid(): return
        cursor = QTextCursor(block)
        cursor.select(QTextCursor.SelectionType.LineUnderCursor)
        text = cursor.selectedText()
        if state:
            text = text.replace("[ ]", "[X]")
        else:
            text = text.replace("[X]", "[ ]").replace("[x]", "[ ]")
        cursor.insertText(text)
       
    def wrap_selection(self, prefix: str = "", suffix: str | None = None, placeholder: str = ""):
        suffix = suffix if suffix is not None else prefix
        cursor = self.texteditor.textCursor()
        selected = cursor.selectedText().replace("\u2029", "\n") or placeholder

        if selected:
            cursor.insertText(f"{prefix}{selected}{suffix}")

        else:
            cursor.insertText(f"{prefix}{self.language.get("text_here", "MDEditor", "text here")}{suffix}")

        self.texteditor.setFocus()

    def moveTo(self, index, select_end = None):
        
        if index != -1:
            cursor = self.texteditor.textCursor()
            cursor.setPosition(index)
            if select_end:
                cursor.setPosition(select_end, QTextCursor.MoveMode.KeepAnchor)

            self.texteditor.setTextCursor(cursor)
            self.texteditor.setFocus()


    def onRedirect(self, url):
        print(url)
        url = os.path.join(self.RootPath, url)
        if os.path.isfile(url) and url.endswith(".md"):
            self.document.load(url)

        
