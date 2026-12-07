from PySide6.QtWidgets import (
    QPlainTextEdit,
    QHBoxLayout,
    QVBoxLayout,
    QSplitter,
    QWidget,
    QTabWidget,
    QLabel,
    QToolBar,
    QFileDialog)

from PySide6.QtCore import (
    QSize,
    QRect,
    Qt, 
    QUrl, 
    Signal)
from PySide6.QtGui import (
    QColor,
    QPainter,
    QShortcut,
    QKeySequence,
    QAction,
    QTextCursor,
    QWheelEvent)

from .customWidgets.ConverterMd import converter
from .customWidgets.TreeFileView import TreeFileView
from .customWidgets.CustomPreview import MarkdownPreview

from .utils.FileSystem import *

from pathlib import Path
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

        def add(text, function):
            action = QAction(language.get(text, "MDToolBar", text), textEditor)
            action.triggered.connect(function)
            self.addAction(action)

        add("new_note", self.textEditor.document.new)
        add("save", self.textEditor.document.save)
        add("save_as", self.textEditor.document.save_as)
        self.addSeparator()
        add("Header", lambda: self.textEditor.wrap_selection("# ", "", placeholder="HEADER"))
        add("List", lambda: self.textEditor.wrap_selection("- ", "", placeholder="list"))
        add("Bold", lambda: self.textEditor.wrap_selection("**", placeholder="BOLD"))
        add("Italic", lambda: self.textEditor.wrap_selection("*", placeholder="text"))
        add("Code", lambda: self.textEditor.wrap_selection("```", placeholder="code"))
        add("Math", lambda: self.textEditor.wrap_selection("$", placeholder="x^2"))
        add("Checklist", lambda: self.textEditor.wrap_selection("- [ ] ", "", placeholder="checklist"))
        add("Linkfile", lambda: self.textEditor.wrap_selection("[", "](url)", placeholder="text"))
        


class DocumentFile:
    def __init__(self, MDEditor):
        self.MDEditor = MDEditor

    def save(self, path):
        path = path or self.MDEditor.actualPath
        if path:
            self.MDEditor.actualPath = path
            self.MDEditor.selectPath(path)
            write_file(path, self.MDEditor.texteditor.toPlainText())

            self.MDEditor.texteditor.document().setModified(False)
            self.MDEditor.pathLabel.setText(self.MDEditor.actualPath.replace(str(self.MDEditor.RootPath), ""))
            self.MDEditor.Saved.emit()

    def save_as(self):
        file, _ = QFileDialog.getSaveFileName(
            self.MDEditor, 
            self.MDEditor.language.get("save_as", default="save as"), 
            self.MDEditor.RootPath, "*.md")

        if not file.endswith(".md"):
            file = file+".md"

        self.save(file)

    def new(self):
        path = self.MDEditor.RootPath
        filename = self.MDEditor.language.get("newNote")+".md"
        newFile(path + f"/{filename}")
    
    def load(self, path):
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

        self.pathLabel = QLabel("**")
        self.pathLabel.setObjectName("MDPathLabel")
        self.pathLabel.setProperty("modified", "blank")
        self.vlayout.addWidget(self.pathLabel, 1)
        self.toolbar = ToolBar(self, language)
        self.vlayout.addWidget(self.toolbar, 10)
        
        self.fileSystemView = TreeFileView(language)
        self.fileSystemView.setMinimumWidth(190)
        
        self.fileSystemView.context_menu_options = {
            f"{language.get("load", default="load")}": lambda: self.document.load(self.fileSystemView.getFile()),
            f"{language.get("save", default="save")}": lambda: self.document.save(self.fileSystemView.getFile()),
            f"{language.get("link_file", "MDEditor", "link file")}": self.linkFile
        }

        self.fileSystemView.setPath("./")
        self.fileSystemView.tree.doubleClicked.connect(lambda: self.document.load(self.fileSystemView.getFile()))
        self.splitter.addWidget(self.fileSystemView)

        self.EditorPreview = QTabWidget()
       
        self.texteditor = customTextEdit()
        self.texteditor.textChanged.connect(self.renderMarkdown)
        self.texteditor.textChanged.connect(self.fileEdited)

        self.texteditor.document().modificationChanged.connect(
        self.fileEdited)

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

        save_shortcut = QShortcut(QKeySequence.StandardKey.Save, self)
        save_shortcut.activated.connect(lambda: self.document.save(self.actualPath))

    def set_root_path(self, path: str):        
        self.RootPath = path
        self.fileSystemView.setPath(path)
        self.fileSystemView.model.setRootPath(path)
        self.fileSystemView.RootPath = path

    def renderMarkdown(self):
        plain_text = self.texteditor.toPlainText()
        convert = converter(plain_text, self.styleMD)
        basedir = (
            Path(self.actualPath).parent
            if self.actualPath
            else (Path(self.RootPath) if self.RootPath else Path.home())
        )

        self.preview.setHtml(convert, QUrl.fromLocalFile(basedir))

    def fileEdited(self):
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
        self.pathLabel.setText(path.replace(str(self.RootPath), ""))
        self.fileSystemView.tree.setCurrentIndex(self.fileSystemView.model.index(path))

    def linkFile(self):
        path = self.fileSystemView.getFile()
        if path:
            name = Path(path).name.split(".")[0]
            self.wrap_selection("[", f"](file://{path})", name)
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

    def onRedirect(self, url):
        url = QUrl(url)
        if url.isLocalFile() and url.toLocalFile().endswith(".md"):
            self.document.load(url.toLocalFile())

        