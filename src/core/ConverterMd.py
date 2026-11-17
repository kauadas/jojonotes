import markdown as md
import re

STYLE = """
body {
    background-color: #282a36;
    margin-left: 10px;
    font-family: sans-serif;
    
}

h1, h2, h3, h4, h5, h6 {
    color: #bd93f9;
    margin-left: 20px;
}

p {
    color: #f8f8f2;
}

a {
    color: rgb(255, 255, 255);
}

a:visited {
    color: rgb(255, 255, 255);
}

a:hover {
    color: rgb(255, 255, 255);
}

a:active {
    color: rgb(255, 255, 255);
}

code {
    color: #8be9fd;
}

li {
    color: #ff5555;
}

"""
def converter(text):
  

    css = "<style>\n%s\n</style>" % STYLE
    return css + md.markdown(text, extensions=[
        'fenced_code', 'tables', 'extra', 'abbr', 'attr_list', 'def_list', 'footnotes', 'md_in_html',
        'admonition', 'codehilite', 'legacy_attrs', 'legacy_em', 'meta', 'nl2br', 'sane_lists', 'smarty', 'toc', 'wikilinks'
    ],output_format="html")