import nbformat
from nbconvert import HTMLExporter


def render_notebook_to_html(notebook_path: str, theme: str = "light") -> str:
    with open(notebook_path, "r", encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)

    html_exporter = HTMLExporter()
    html_exporter.template_name = "classic"

    body, _ = html_exporter.from_notebook_node(nb)

    if theme == "dark":
        dark_css = """
        <style>
            body { background-color: #1e1e1e !important; color: #d4d4d4 !important; }
            .jp-Cell { background-color: #252526 !important; }
            .jp-InputArea-editor { background-color: #1e1e1e !important; }
            pre, code { background-color: #2d2d2d !important; color: #d4d4d4 !important; }
            .jp-RenderedHTMLCommon { color: #d4d4d4 !important; }
            table, th, td { border-color: #555 !important; color: #d4d4d4 !important; }
            h1, h2, h3, h4, h5, h6 { color: #e0e0e0 !important; }
            a { color: #6cb6ff !important; }
        </style>
        """
        body = body.replace("</head>", dark_css + "</head>")

    return body
