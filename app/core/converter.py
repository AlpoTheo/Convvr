import base64
import mimetypes
import re
from pathlib import Path

import nbformat
from xhtml2pdf import pisa


class NotebookConverter:
    """Jupyter Notebook → PDF converter using xhtml2pdf."""

    def __init__(self):
        self._notebook_dir = Path(".")

    def convert(self, notebook_path: str, settings: dict) -> str:
        output_dir = Path(settings.get("output_dir", "."))
        output_dir.mkdir(parents=True, exist_ok=True)

        self._notebook_dir = Path(notebook_path).parent
        output_format = settings.get("output_format", "PDF").upper()

        stem = Path(notebook_path).stem

        with open(notebook_path, "r", encoding="utf-8") as f:
            nb = nbformat.read(f, as_version=4)

        if output_format == "MARKDOWN":
            output_path = output_dir / f"{stem}.md"
            md_content = self._build_markdown(nb)
            with open(str(output_path), "w", encoding="utf-8") as f:
                f.write(md_content)
            return str(output_path)

        html_body = self._build_html(nb, settings)

        if output_format == "HTML":
            output_path = output_dir / f"{stem}.html"
            with open(str(output_path), "w", encoding="utf-8") as f:
                f.write(html_body)
            return str(output_path)

        # Default: PDF
        output_path = output_dir / f"{stem}.pdf"
        with open(str(output_path), "wb") as pdf_file:
            status = pisa.CreatePDF(html_body, dest=pdf_file)

        if status.err:
            raise RuntimeError(f"PDF olusturma hatasi: {status.err}")

        return str(output_path)

    # ── HTML builder ──────────────────────────────────────────────

    def _build_html(self, nb, settings: dict) -> str:
        from app.config import TEMPLATES

        font_size = settings.get("font_size", 11)
        orientation = settings.get("orientation", "portrait")
        page_size = settings.get("page_size", "A4").lower()
        theme = settings.get("pdf_theme", "light")
        template_key = settings.get("template", "minimalist")
        tpl = TEMPLATES.get(template_key, TEMPLATES["minimalist"])

        font_family = tpl["font_family"]

        if theme == "dark":
            bg = "#1e1e1e"; fg = "#d4d4d4"; code_bg = "#2d2d2d"
            heading = "#e0e0e0"; border = "#555"; out_border = tpl["accent_color"]
            tbl_header_bg = "#3a3a3a"; tbl_stripe = "#2a2a2a"
            tbl_header_fg = "#e0e0e0"
        else:
            bg = "#ffffff"; fg = "#000000"; code_bg = "#f7f7f7"
            heading = tpl["header_color"]; border = "#ddd"
            out_border = tpl["accent_color"]
            tbl_header_bg = tpl["table_header_bg"]
            tbl_header_fg = tpl["table_header_fg"]
            tbl_stripe = "#f2f2f2"

        css = f"""
        @page {{
            size: {page_size} {"landscape" if orientation == "landscape" else "portrait"};
            margin: 1.5cm;
        }}
        body {{
            font-family: {font_family};
            font-size: {font_size}pt;
            background-color: {bg};
            color: {fg};
            line-height: 1.6;
        }}
        h1 {{ font-size: {font_size + 8}pt; color: {heading}; margin: 16px 0 8px 0; }}
        h2 {{ font-size: {font_size + 5}pt; color: {heading}; margin: 14px 0 6px 0; }}
        h3 {{ font-size: {font_size + 3}pt; color: {heading}; margin: 12px 0 6px 0; }}
        h4, h5, h6 {{ font-size: {font_size + 1}pt; color: {heading}; margin: 10px 0 4px 0; }}
        pre {{
            font-family: Courier, monospace;
            font-size: {max(font_size - 1, 8)}pt;
            background-color: {code_bg};
            color: {fg};
            border: {tpl["code_border"]};
            padding: 8px;
            margin: 6px 0;
        }}
        code {{
            font-family: Courier, monospace;
            font-size: {max(font_size - 1, 8)}pt;
            background-color: {code_bg};
            padding: 1px 3px;
        }}
        .output pre {{
            border-left: 3px solid {out_border};
            background-color: {code_bg};
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 8px 0;
        }}
        th, td {{
            border: 1px solid {border};
            padding: 6px 10px;
            text-align: left;
            font-size: {font_size}pt;
        }}
        th {{
            background-color: {tbl_header_bg};
            color: {tbl_header_fg};
            font-weight: bold;
        }}
        tr.stripe {{ background-color: {tbl_stripe}; }}
        img {{
            max-width: 100%;
        }}
        .cell {{ margin-bottom: 14px; }}
        .cell-type {{
            font-size: {max(font_size - 2, 7)}pt;
            color: #999;
            margin-bottom: 2px;
        }}
        hr {{ border: none; border-top: 1px solid {border}; margin: 10px 0; }}
        """

        cells_html = []
        for cell in nb.cells:
            cell_type = cell.get("cell_type", "raw")
            source = cell.get("source", "")

            if cell_type == "markdown":
                md_html = self._markdown_to_html(source)
                cells_html.append(f'<div class="cell">{md_html}</div>')

            elif cell_type == "code":
                formatted = self._format_code(source)
                cell_html = f'<div class="cell"><div class="cell-type">In:</div><pre>{formatted}</pre>'

                outputs = cell.get("outputs", [])
                for out in outputs:
                    out_html = self._render_output(out)
                    if out_html:
                        cell_html += f'<div class="output">{out_html}</div>'

                cell_html += '</div>'
                cells_html.append(cell_html)

            else:
                formatted = self._format_code(source)
                cells_html.append(f'<div class="cell"><pre>{formatted}</pre></div>')

        body_content = "\n".join(cells_html)

        return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>{css}</style></head>
<body>{body_content}</body>
</html>"""

    # ── Output rendering (images, HTML tables, text) ─────────────

    def _render_output(self, output: dict) -> str:
        otype = output.get("output_type", "")
        data = output.get("data", {})

        # Priority 1: Images (base64 encoded from matplotlib, PIL, etc.)
        for mime in ("image/png", "image/jpeg", "image/gif", "image/svg+xml"):
            if mime in data:
                img_data = data[mime]
                if isinstance(img_data, list):
                    img_data = "".join(img_data)

                if mime == "image/svg+xml":
                    # SVG: try to render, fallback to placeholder
                    return f'<div class="cell-type">Out:</div><p>[SVG graphic]</p>'

                # Base64 image
                return (
                    f'<div class="cell-type">Out:</div>'
                    f'<img src="data:{mime};base64,{img_data.strip()}">'
                )

        # Priority 2: HTML output (pandas DataFrames, styled tables)
        if "text/html" in data:
            html = data["text/html"]
            if isinstance(html, list):
                html = "".join(html)
            # Clean up: remove <style> blocks that break xhtml2pdf
            html = re.sub(r"<style[\s\S]*?</style>", "", html, flags=re.IGNORECASE)
            return f'<div class="cell-type">Out:</div>{html}'

        # Priority 3: Plain text
        if otype == "stream":
            text = output.get("text", "")
            if isinstance(text, list):
                text = "".join(text)
            if text.strip():
                return f'<div class="cell-type">Out:</div><pre>{self._format_code(text)}</pre>'

        if otype in ("execute_result", "display_data"):
            if "text/plain" in data:
                text = data["text/plain"]
                if isinstance(text, list):
                    text = "".join(text)
                if text.strip():
                    return f'<div class="cell-type">Out:</div><pre>{self._format_code(text)}</pre>'

        if otype == "error":
            tb = output.get("traceback", [])
            # Strip ANSI color codes
            clean = re.sub(r"\x1b\[[0-9;]*m", "", "\n".join(tb))
            return f'<div class="cell-type">Error:</div><pre>{self._format_code(clean)}</pre>'

        return ""

    # ── Markdown → HTML ──────────────────────────────────────────

    def _markdown_to_html(self, md_text: str) -> str:
        lines = md_text.split("\n")
        html_parts = []
        in_list = False
        list_type = "ul"
        in_code_block = False
        code_block_lines = []
        in_table = False
        table_rows = []

        for line in lines:
            # Code blocks
            if line.startswith("```"):
                if in_code_block:
                    html_parts.append("<pre>" + self._format_code("\n".join(code_block_lines)) + "</pre>")
                    code_block_lines = []
                    in_code_block = False
                else:
                    self._close_list(html_parts, in_list, list_type)
                    in_list = False
                    in_code_block = True
                continue

            if in_code_block:
                code_block_lines.append(line)
                continue

            # Table rows (| col1 | col2 |)
            if re.match(r"^\s*\|", line):
                # Check if separator row (|---|---|)
                if re.match(r"^\s*\|[\s\-:|]+\|\s*$", line):
                    continue  # skip separator
                self._close_list(html_parts, in_list, list_type)
                in_list = False
                if not in_table:
                    in_table = True
                    table_rows = []
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                table_rows.append(cells)
                continue
            elif in_table:
                html_parts.append(self._build_table(table_rows))
                in_table = False
                table_rows = []

            # Raw HTML lines (img, table, div, etc.)
            stripped = line.strip()
            if re.match(r"^<(img|table|div|tr|td|th|br|hr|iframe|video|audio|figure|figcaption|details|summary)\b", stripped, re.IGNORECASE):
                self._close_list(html_parts, in_list, list_type)
                in_list = False
                # Embed local images as base64
                processed = self._process_html_images(stripped)
                html_parts.append(processed)
                continue

            # Headings
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading_match:
                self._close_list(html_parts, in_list, list_type)
                in_list = False
                level = len(heading_match.group(1))
                text = heading_match.group(2)
                html_parts.append(f"<h{level}>{self._inline_md(text)}</h{level}>")
                continue

            # Unordered list
            if re.match(r"^[\s]*[-*+]\s", line):
                text = re.sub(r"^[\s]*[-*+]\s", "", line)
                if not in_list or list_type != "ul":
                    self._close_list(html_parts, in_list, list_type)
                    html_parts.append("<ul>")
                    in_list = True
                    list_type = "ul"
                html_parts.append(f"<li>{self._inline_md(text.strip())}</li>")
                continue

            # Ordered list
            if re.match(r"^[\s]*\d+\.\s", line):
                text = re.sub(r"^[\s]*\d+\.\s", "", line)
                if not in_list or list_type != "ol":
                    self._close_list(html_parts, in_list, list_type)
                    html_parts.append("<ol>")
                    in_list = True
                    list_type = "ol"
                html_parts.append(f"<li>{self._inline_md(text.strip())}</li>")
                continue

            # Horizontal rule
            if re.match(r"^[-*_]{3,}\s*$", stripped):
                self._close_list(html_parts, in_list, list_type)
                in_list = False
                html_parts.append("<hr>")
                continue

            # Empty line
            if stripped == "":
                self._close_list(html_parts, in_list, list_type)
                in_list = False
                html_parts.append("<br>")
                continue

            # Regular paragraph
            self._close_list(html_parts, in_list, list_type)
            in_list = False
            html_parts.append(f"<p>{self._inline_md(line)}</p>")

        # Cleanup
        self._close_list(html_parts, in_list, list_type)
        if in_code_block:
            html_parts.append("<pre>" + self._format_code("\n".join(code_block_lines)) + "</pre>")
        if in_table:
            html_parts.append(self._build_table(table_rows))

        return "\n".join(html_parts)

    def _close_list(self, html_parts, in_list, list_type):
        if in_list:
            html_parts.append(f"</{list_type}>")

    def _build_table(self, rows: list) -> str:
        if not rows:
            return ""
        html = '<table>'
        # First row = header
        html += '<tr>'
        for cell in rows[0]:
            html += f'<th>{self._inline_md(cell)}</th>'
        html += '</tr>'
        # Data rows with alternating stripes
        for i, row in enumerate(rows[1:]):
            cls = ' class="stripe"' if i % 2 == 1 else ''
            html += f'<tr{cls}>'
            for cell in row:
                html += f'<td>{self._inline_md(cell)}</td>'
            html += '</tr>'
        html += '</table>'
        return html

    # ── Image handling ────────────────────────────────────────────

    def _process_html_images(self, html: str) -> str:
        """Find <img src="file.png"> and convert local files to base64."""
        def replace_img(match):
            full_tag = match.group(0)
            src_match = re.search(r'src\s*=\s*["\']([^"\']+)["\']', full_tag)
            if not src_match:
                return full_tag
            src = src_match.group(1)
            # Already base64 or URL
            if src.startswith("data:") or src.startswith("http://") or src.startswith("https://"):
                return full_tag
            # Local file → base64
            b64 = self._local_image_to_base64(src)
            if b64:
                return full_tag.replace(src, b64)
            return full_tag

        return re.sub(r"<img\b[^>]*>", replace_img, html, flags=re.IGNORECASE)

    def _local_image_to_base64(self, src: str) -> str:
        """Convert a local image file path to a base64 data URI."""
        # Try relative to notebook directory
        img_path = self._notebook_dir / src
        if not img_path.exists():
            # Try absolute
            img_path = Path(src)
        if not img_path.exists():
            return ""
        try:
            mime, _ = mimetypes.guess_type(str(img_path))
            if not mime or not mime.startswith("image/"):
                mime = "image/png"
            with open(img_path, "rb") as f:
                data = base64.b64encode(f.read()).decode("utf-8")
            return f"data:{mime};base64,{data}"
        except Exception:
            return ""

    # ── Inline markdown ───────────────────────────────────────────

    def _inline_md(self, text: str) -> str:
        text = self._escape_html(text)
        # Bold
        text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
        text = re.sub(r"__(.+?)__", r"<b>\1</b>", text)
        # Italic
        text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
        text = re.sub(r"_(.+?)_", r"<i>\1</i>", text)
        # Inline code
        text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
        # Links
        text = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)
        # Images in markdown syntax: ![alt](src)
        def md_img_replace(m):
            alt = m.group(1)
            src = m.group(2)
            b64 = self._local_image_to_base64(src)
            if b64:
                return f'<img src="{b64}" alt="{alt}">'
            return f'<img src="{src}" alt="{alt}">'
        text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", md_img_replace, text)
        return text

    # ── Code formatting ───────────────────────────────────────────

    def _escape_html(self, text: str) -> str:
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )

    def _format_code(self, text: str) -> str:
        """Escape HTML and convert whitespace for xhtml2pdf."""
        escaped = self._escape_html(text)
        lines = escaped.split("\n")
        formatted = []
        for line in lines:
            stripped = line.lstrip(" ")
            indent_count = len(line) - len(stripped)
            tab_stripped = stripped.lstrip("\t")
            tab_count = len(stripped) - len(tab_stripped)
            total_indent = indent_count + (tab_count * 4)
            formatted.append("&nbsp;" * total_indent + tab_stripped)
        return "<br/>".join(formatted)

    # ── Markdown export ───────────────────────────────────────────

    def _build_markdown(self, nb) -> str:
        """Export notebook as clean Markdown."""
        parts = []
        for cell in nb.cells:
            cell_type = cell.get("cell_type", "raw")
            source = cell.get("source", "")

            if cell_type == "markdown":
                parts.append(source)
                parts.append("")

            elif cell_type == "code":
                parts.append("```python")
                parts.append(source)
                parts.append("```")

                for out in cell.get("outputs", []):
                    out_text = self._extract_output_text(out)
                    if out_text:
                        parts.append("")
                        parts.append("**Output:**")
                        parts.append("```")
                        parts.append(out_text.strip())
                        parts.append("```")
                parts.append("")

            else:
                parts.append(source)
                parts.append("")

        return "\n".join(parts)
