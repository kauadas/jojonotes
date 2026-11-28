from PySide6.QtWidgets import (QPlainTextEdit, QHBoxLayout, 
                               QVBoxLayout, QWidget, QTabWidget,
                               QLabel, QToolBar)

from PySide6.QtCore import QSize, QRect, Qt, QUrl, Signal
from PySide6.QtGui import (QColor, QPainter, QShortcut
                           , QKeySequence, QAction, QTextCursor)

from .customWidgets.ConverterMd import converter
from .customWidgets.TreeFileView import TreeFileView
from .customWidgets.CustomPreview import MarkdownPreview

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
        add_header.triggered.connect(lambda: self.put_text("# "))
        self.addAction(add_header)

        add_list = QAction("-", textEditor)
        add_list.triggered.connect(lambda: self.put_text("- "))
        self.addAction(add_list)

        add_strong = QAction("BOLD", textEditor)
        add_strong.triggered.connect(lambda: self.put_text(f"**{language['MDEditor']['Text_here']}**"))
        self.addAction(add_strong)

    def put_text(self, text):
        self.textEditor.insertPlainText(text)
        self.textEditor.setFocus()


class MarkdownEditor(QWidget):
    Saved = Signal()
    def __init__(self, language):
        super().__init__()
        self.hlayout = QHBoxLayout(self)
        self.vlayout = QVBoxLayout()

        self.actualPath = ""
        self.styleMD = ""
        self.lastEditorContent = ""
        
        self.tree_ = TreeFileView(language)
        self.tree_.context_menu_options = {
            f"{language["load"]}": lambda: self.load(self.tree_.getFile()),
            f"{language["save"]}": self.save,
            f"{language["MDEditor"]["link_file"]}": self.link_file
        }

        self.tree_.setPath("./")
        self.tree_.tree.doubleClicked.connect(lambda: self.load(self.tree_.getFile()))
        self.hlayout.addWidget(self.tree_, 10)

        self.tabs = QTabWidget()
       
        self.pathLabel = QLabel("**")
        self.pathLabel.setObjectName("MDPathLabel")
        self.vlayout.addWidget(self.pathLabel, 1)
        
        self.texteditor = customTextEdit()
        self.texteditor.textChanged.connect(self.update_markdown)
        self.texteditor.textChanged.connect(self.file_edited)
        self.texteditor.document().modificationChanged.connect(
        self.file_edited)

        self.preview = MarkdownPreview()
        self.preview.bridge.redirected.connect(self.on_redirect)
        self.preview.bridge.check.connect(self.on_checklist_changed)
        self.update_markdown()

        self.tabs.addTab(self.preview, language["MDEditor"]["Preview"])
        self.tabs.addTab(self.texteditor, language["MDEditor"]["Editor"])

        self.toolbar =ToolBar(self.texteditor, language)
        self.vlayout.addWidget(self.toolbar, 1)
        
        self.vlayout.addWidget(self.tabs, 98)
        self.hlayout.addLayout(self.vlayout, 90)

        save_shortcut = QShortcut(QKeySequence.StandardKey.Save, self)
        save_shortcut.activated.connect(lambda: self.save(self.actualPath))

    def set_root_path(self, path: str):        
        self.RootPath = path
        self.tree_.setPath(path)
        self.tree_.model.setRootPath(path)
        self.tree_.RootPath = path

    def update_markdown(self):
        plain_text = self.texteditor.toPlainText()
        convert = converter(plain_text, self.styleMD)
        
        self.preview.setHtml(convert)

    def file_edited(self):
        modified = self.texteditor.document().isModified()
        if self.actualPath and modified:
            self.pathLabel.setText("*"+self.actualPath.replace(str(self.RootPath), ""))

        elif not modified:
            self.pathLabel.setText(self.actualPath.replace(str(self.RootPath), ""))

    def select_path(self, path):
        self.pathLabel.setText(path.replace(str(self.RootPath), ""))
        self.tree_.tree.setCurrentIndex(self.tree_.model.index(path))

    def load(self, path):
        if path and os.path.isfile(path):
            self.actualPath = path
            with open(path, "r", encoding="utf-8") as f:
                data = f.read()
                f.close()
            self.texteditor.setPlainText(data)
            self.texteditor.document().setModified(False)
            self.select_path(path)

        elif not path:
            self.actualPath = ""
            self.texteditor.setPlainText("")
            self.texteditor.document().setModified(False)


            
    def save(self, path: str):
        path = path or self.actualPath
        if path:
            self.actualPath = path
            self.select_path(path)
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.texteditor.toPlainText())
                f.close()

            self.texteditor.document().setModified(False)
            self.pathLabel.setText(self.actualPath.replace(str(self.RootPath), ""))
            self.Saved.emit()
            

    def link_file(self):
        path = self.tree_.getFile()
        if path:
            name = Path(path).name.split(".")[0]
            self.texteditor.textCursor().insertText(f"[{name}](file://{path})")
            self.texteditor.setFocus()

    def on_checklist_changed(self,id, state):
        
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
       

    def on_redirect(self, url):
        url = QUrl(url)

        if url.isLocalFile() and url.toLocalFile().endswith(".md"):
            self.load(url.toLocalFile())

        