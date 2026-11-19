from PySide6.QtWidgets import (QPlainTextEdit, QHBoxLayout, 
                               QVBoxLayout, QWidget, QTabWidget,
                               QLabel, QPushButton)

from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtCore import QSize, QRect, Qt
from PySide6.QtGui import QColor, QPainter, QShortcut, QKeySequence
from .customWidgets.ConverterMd import converter
from .customWidgets.TreeFileView import TreeFileView

from pathlib import Path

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

        self.blockCountChanged.connect(self.line_number_area_width)
        self.updateRequest.connect(self.update_linear_number_area)

        self.update_linear_number_area_width(0)

    def line_number_area_width(self):
        digits = 1
        max_blocks = max(1, self.blockCount())
        while max_blocks >= 10:
            max_blocks /= 10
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

class ToolBar(QWidget):
    def __init__(self, texteditor: QPlainTextEdit):
        super().__init__()
        self.hlayout = QHBoxLayout(self)
        self.texteditor = texteditor
        self.setObjectName("MDToolbar")

        self.add_header = QPushButton("#")
        self.add_header.clicked.connect(lambda: self.put_text("# "))
        

        self.add_list = QPushButton("-")
        
        self.add_list.clicked.connect(lambda: self.put_text("- "))

        self.add_strong = QPushButton("Bold")
                
        self.add_strong.clicked.connect(lambda: self.put_text("**Text here**"))

        self.hlayout.addWidget(self.add_header)
        self.hlayout.addWidget(self.add_list)
        self.hlayout.addWidget(self.add_strong)

        self.setMaximumWidth(len(self.children()*30))

    def put_text(self, text):
        self.texteditor.insertPlainText(text)
        self.texteditor.setFocus()




class MarkdownEditor(QWidget):
    def __init__(self):
        super().__init__()
        self.hlayout = QHBoxLayout(self)
        self.vlayout = QVBoxLayout()

        self.actualPath = ""
        self.styleMD = ""
        self.lastEditorContent = ""
        
        self.tree_ = TreeFileView()
        self.tree_.context_menu_options = {
            "load": lambda: self.load(self.tree_.getFile()),
            "save": self.save,
            "link file": self.link_file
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
        self.preview = QWebEngineView()
        self.preview.setUrl("about:blank")
        self.preview.loadFinished.connect(self.on_redirect)
        settings = self.preview.page().settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        self.update_markdown()

        self.tabs.addTab(self.preview, "preview")
        self.tabs.addTab(self.texteditor, "edit")

        self.toolbar =ToolBar(self.texteditor)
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
        saved = self.texteditor.toPlainText() == self.lastEditorContent
        if self.actualPath and not saved:
            self.pathLabel.setText("*"+self.actualPath.replace(str(self.RootPath), ""))

        elif saved:
            self.pathLabel.setText(self.actualPath.replace(str(self.RootPath), ""))


    def select_path(self, path):
        self.actualPath = path
        print(self.RootPath)
        self.pathLabel.setText(path.replace(str(self.RootPath), ""))
        self.tree_.tree.setCurrentIndex(self.tree_.model.index(path))

    def load(self, path):
        
        if path:
            
            with open(path, "r", encoding="utf-8") as f:
                data = f.read()
                f.close()
            self.texteditor.setPlainText(data)
            self.lastEditorContent = self.texteditor.toPlainText()
            self.select_path(path)
            


    def save(self, path: str):
        path = self.tree_.getFile() or path
        if path:
            self.select_path(path)
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.texteditor.toPlainText())
                f.close()
            self.lastEditorContent = self.texteditor.toPlainText()

            self.pathLabel.setText(self.actualPath.replace(str(self.RootPath), ""))

    def link_file(self):
        path = self.tree_.getFile()
        if path:
            name = Path(path).name.split(".")[0]
            self.texteditor.textCursor().insertText(f"[{name}](file://{path})")
            self.texteditor.setFocus()

    def on_redirect(self, _):
        url = self.preview.url().toString()

        if url.endswith(".md"):
            path = url.replace("file://", "")
            self.load(path)