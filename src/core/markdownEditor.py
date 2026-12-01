from PySide6.QtWidgets import (QPlainTextEdit, QHBoxLayout, 
                               QVBoxLayout, QWidget, QTabWidget,
                               QLabel, QToolBar)

from PySide6.QtCore import QSize, QRect, Qt, QUrl, Signal
from PySide6.QtGui import (QColor, QPainter, QShortcut
                           , QKeySequence, QAction, QTextCursor)

from .customWidgets.ConverterMd import converter
from .customWidgets.TreeFileView import TreeFileView
from .customWidgets.CustomPreview import MarkdownPreview

from .utils.FileSystem import *

from pathlib import Path
import os



__all__ = ["MarkdownEditor"]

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

    def lineNumberAreaPaintEvent(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor("#393939"))

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(QColor("#08FA00"))
                painter.drawText(
                    0, top, self.line_number_area.width() - 2, self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight, number
                )

            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            block_number += 1

class ToolBar(QToolBar):
    def __init__(self, textEditor, language):
        super().__init__()
        self.textEditor = textEditor
        self.setObjectName("MDToolbar")
        add_header = QAction("#", textEditor)
        add_header.triggered.connect(lambda: self.putText("# "))
        self.addAction(add_header)

        add_list = QAction("-", textEditor)
        add_list.triggered.connect(lambda: self.putText("- "))
        self.addAction(add_list)

        add_strong = QAction("BOLD", textEditor)
        add_strong.triggered.connect(lambda: self.putText(f"**{language['MDEditor']['Text_here']}**"))
        self.addAction(add_strong)

    def putText(self, text):
        self.textEditor.insertPlainText(text)
        self.textEditor.setFocus()


class DocumentFile:
    def __init__(self, MDEditor):
        self.MDEditor = MDEditor

    def save(self, path):
        path = path or self.MDEditor.actualPath
        if path:
            self.MDEditor.actualPath = path
            self.MDEditor.selectPath(path)
            save(path, self.MDEditor.texteditor.toPlainText())

            self.MDEditor.texteditor.document().setModified(False)
            self.MDEditor.pathLabel.setText(self.MDEditor.actualPath.replace(str(self.MDEditor.RootPath), ""))
            self.MDEditor.Saved.emit()

    def load(self, path):
        if path and os.path.isfile(path):
            self.MDEditor.actualPath = path
            data = load(path)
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
        self.vlayout = QVBoxLayout()

        self.actualPath = ""
        self.styleMD = ""
        self.lastEditorContent = ""
        
        self.fileSystemView = TreeFileView(language)
        self.document = DocumentFile(self)
        self.fileSystemView.context_menu_options = {
            f"{language["load"]}": lambda: self.document.load(self.fileSystemView.getFile()),
            f"{language["save"]}": lambda: self.document.save(self.fileSystemView.getFile()),
            f"{language["MDEditor"]["link_file"]}": self.linkFile
        }

        self.fileSystemView.setPath("./")
        self.fileSystemView.tree.doubleClicked.connect(lambda: self.document.load(self.fileSystemView.getFile()))
        self.hlayout.addWidget(self.fileSystemView, 10)

        self.tabs = QTabWidget()
       
        self.pathLabel = QLabel("**")
        self.pathLabel.setObjectName("MDPathLabel")
        self.vlayout.addWidget(self.pathLabel, 1)
        
        self.texteditor = customTextEdit()
        self.texteditor.textChanged.connect(self.updateMarkdown)
        self.texteditor.textChanged.connect(self.fileEdited)
        self.texteditor.document().modificationChanged.connect(
        self.fileEdited)

        self.preview = MarkdownPreview()
        self.preview.bridge.redirected.connect(self.onRedirect)
        self.preview.bridge.check.connect(self.onChecklistChanged)
        self.updateMarkdown()

        self.tabs.addTab(self.preview, language["MDEditor"]["Preview"])
        self.tabs.addTab(self.texteditor, language["MDEditor"]["Editor"])

        self.toolbar =ToolBar(self.texteditor, language)
        self.vlayout.addWidget(self.toolbar, 1)
        
        self.vlayout.addWidget(self.tabs, 98)
        self.hlayout.addLayout(self.vlayout, 90)

        save_shortcut = QShortcut(QKeySequence.StandardKey.Save, self)
        save_shortcut.activated.connect(lambda: self.document.save(self.actualPath))

    def set_root_path(self, path: str):        
        self.RootPath = path
        self.fileSystemView.setPath(path)
        self.fileSystemView.model.setRootPath(path)
        self.fileSystemView.RootPath = path

    def updateMarkdown(self):
        plain_text = self.texteditor.toPlainText()
        convert = converter(plain_text, self.styleMD)
        
        self.preview.setHtml(convert)

    def fileEdited(self):
        modified = self.texteditor.document().isModified()
        if self.actualPath and modified:
            self.pathLabel.setText("*"+self.actualPath.replace(str(self.RootPath), ""))

        elif not modified:
            self.pathLabel.setText(self.actualPath.replace(str(self.RootPath), ""))

    def selectPath(self, path):
        self.pathLabel.setText(path.replace(str(self.RootPath), ""))
        self.fileSystemView.tree.setCurrentIndex(self.fileSystemView.model.index(path))

    def linkFile(self):
        path = self.fileSystemView.getFile()
        if path:
            name = Path(path).name.split(".")[0]
            self.texteditor.textCursor().insertText(f"[{name}](file://{path})")
            self.texteditor.setFocus()

    def onChecklistChanged(self,id, state):
        
        line = int(id.replace("CB", ""))
        block = self.texteditor.document().findBlockByNumber(line)
        if not block.isValid():
            return

        cursor = QTextCursor(block)
        cursor.select(QTextCursor.SelectionType.LineUnderCursor)

        text = cursor.selectedText()
        if state:
            text = text.replace("[ ]", "[X]")
        else:
            text = text.replace("[X]", "[ ]").replace("[x]", "[ ]")
        cursor.insertText(text)
       

    def onRedirect(self, url):
        url = QUrl(url)

        if url.isLocalFile() and url.toLocalFile().endswith(".md"):
            self.document.load(url.toLocalFile())

        