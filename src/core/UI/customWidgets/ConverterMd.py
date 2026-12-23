import markdown as md
import re
import latex2mathml.converter

__all__ = ["converter"]
checklist_pattern = checklist_pattern = r"^([ \t]*)[-*+]\s+\[([ xX])\]\s+(.+)$"
latex_pattern = r"(?s)\$\$(.+?)\$\$"
latex_inline_pattern = r"(?<!\$)\$(?!\$)([^\n$]+?)\$(?!\$)"
def setCheckList(text: str):
    
    new_text = ""
    i = 0
    for line in text.splitlines():
        checklist = re.match(checklist_pattern, line)
        if checklist:
            indent = checklist.group(1)
            indent_html = indent.replace("\t", "&emsp;" * 4).replace(" ", "&nbsp;")
            completed = " checked" if checklist.group(2).lower() == "x" else ""
            new_text += f'''<div class="checklist">
            {indent_html}<input type="checkbox" id="CB{i}"{completed}/>
            <label>{checklist.group(3)}</label>
            </div>'''
            
        else:
            new_text += line + "\n"

        i += 1

    return new_text

def latexConverter(text: str):
    latexs = re.findall(latex_inline_pattern, text)
    for latex in latexs:
        try:
            html = latex2mathml.converter.convert(latex, display="inline")
        except:
            html = latex

        text = text.replace(f"${latex}$", html)

    latexs = re.findall(latex_pattern, text)
    for latex in latexs:
        try:
            html = latex2mathml.converter.convert(latex, display="block")
        except:
            html = latex

        text = text.replace(f"$${latex}$$", html)
    return text

def converter(text, STYLE):
    css = "<style>\n%s\n</style>" % STYLE

    text = text.expandtabs(4)
    text = setCheckList(text)
    text = latexConverter(text)
    return css + md.markdown(text, extensions=["nl2br",
        'fenced_code', 'tables', 'extra', 'abbr', 'attr_list', 'def_list', 'footnotes', 'md_in_html',
        'admonition', 'codehilite', 'legacy_attrs', 'legacy_em', 'meta', 'nl2br', 'sane_lists', 'smarty', 'toc', 'wikilinks'
    ],output_format="html")
