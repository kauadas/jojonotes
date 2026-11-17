import markdown as md
import re

STYLE =  open("/home/kstocker/Documentos/programação/jojonotes/src/core/customWidgets/md.css").read()
def converter(text):
  

    css = "<style>\n%s\n</style>" % STYLE
    return css + md.markdown(text, extensions=[
        'fenced_code', 'tables', 'extra', 'abbr', 'attr_list', 'def_list', 'footnotes', 'md_in_html',
        'admonition', 'codehilite', 'legacy_attrs', 'legacy_em', 'meta', 'nl2br', 'sane_lists', 'smarty', 'toc', 'wikilinks'
    ],output_format="html")