import re
from pathlib import Path

import nbformat
from nbconvert import HTMLExporter
from xhtml2pdf import pisa


class NotebookConverter:
    def convert(self, notebook_path: str, settings: dict) -> str:
        output_dir = Path(settings.get("output_dir", "."))
        output_dir.mkdir(parents=True, exist_ok=True)

        stem = Path(notebook_path).stem
        output_path = output_dir / f"{stem}.pdf"

        with open(notebook_path, "r", encoding="utf-8") as f:
            nb = nbformat.read(f, as_version=4)

        html_body = self._build_clean_html(nb, settings)

        with open(str(output_path), "wb") as pdf_file:
            status = pisa.CreatePDF(html_body, dest=pdf_file)

        if status.err:
            raise RuntimeError(f"PDF olusturma hatasi: {status.err}")

        return str(output_path)

    def _build_clean_html(self, nb, settings: dict) -> str:
        font_size = settings.get("font_size", 11)
        orientation = settings.get("orientation", "portrait")
        page_size = settings.get("page_size", "A4").lower()
        theme = settings.get("pdf_theme", "light")

        if theme == "dark":
            bg = "#1e1e1e"; fg = "#d4d4d4"; code_bg = "#2d2d2d"
            heading = "#e0e0e0"; border = "#555"; out_border = "#2980b9"
        else:
            bg = "#ffffff"; fg = "#000000"; code_bg = "#f7f7f7"
            heading = "#333333"; border = "#ddd"; out_border = "#2980b9"

        css = f"""
        @page {{
            size: {page_size} {"landscape" if orientation == "landscape" else "portrait"};
            margin: 1.5cm;
        }}
        body {{
            font-family: Helvetica, Arial, sans-serif;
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
            border: 1px solid {border};
            padding: 8px;
            margin: 6px 0;
            white-space: pre-wrap;
            word-wrap: break-word;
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
            padding: 5px 8px;
            text-align: left;
            font-size: {font_size}pt;
        }}
        th {{ background-color: {code_bg}; font-weight: bold; }}
        img {{ max-width: 100%; }}
        .cell {{ margin-bottom: 12px; }}
        .cell-type {{ font-size: {max(font_size - 2, 7)}pt; color: #999; margin-bottom: 2px; }}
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
                    out_text = self._extract_output_text(out)
                    if out_text:
                        formatted_out = self._format_code(out_text)
                        cell_html += f'<div class="output"><div class="cell-type">Out:</div><pre>{formatted_out}</pre></div>'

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

    def _markdown_to_html(self, md_text: str) -> str:
        lines = md_text.split("\n")
        html_parts = []
        in_list = False
        in_code_block = False
        code_block_lines = []

        for line in lines:
            if line.startswith("```"):
                if in_code_block:
                    html_parts.append("<pre>" + self._format_code("\n".join(code_block_lines)) + "</pre>")
                    code_block_lines = []
                    in_code_block = False
                else:
                    in_code_block = True
                continue

            if in_code_block:
                code_block_lines.append(line)
                continue

            if line.startswith("######"):
                html_parts.append(f"<h6>{self._inline_md(line[6:].strip())}</h6>")
            elif line.startswith("#####"):
                html_parts.append(f"<h5>{self._inline_md(line[5:].strip())}</h5>")
            elif line.startswith("####"):
                html_parts.append(f"<h4>{self._inline_md(line[4:].strip())}</h4>")
            elif line.startswith("###"):
                html_parts.append(f"<h3>{self._inline_md(line[3:].strip())}</h3>")
            elif line.startswith("##"):
                html_parts.append(f"<h2>{self._inline_md(line[2:].strip())}</h2>")
            elif line.startswith("#"):
                html_parts.append(f"<h1>{self._inline_md(line[1:].strip())}</h1>")
            elif line.startswith("- ") or line.startswith("* "):
                if not in_list:
                    html_parts.append("<ul>")
                    in_list = True
                html_parts.append(f"<li>{self._inline_md(line[2:].strip())}</li>")
            elif re.match(r"^\d+\.\s", line):
                if not in_list:
                    html_parts.append("<ol>")
                    in_list = True
                text = re.sub(r"^\d+\.\s", "", line)
                html_parts.append(f"<li>{self._inline_md(text.strip())}</li>")
            elif line.startswith("---") or line.startswith("***"):
                if in_list:
                    html_parts.append("</ul>" if in_list else "</ol>")
                    in_list = False
                html_parts.append("<hr>")
            elif line.strip() == "":
                if in_list:
                    html_parts.append("</ul>")
                    in_list = False
                html_parts.append("<br>")
            else:
                if in_list:
                    html_parts.append("</ul>")
                    in_list = False
                html_parts.append(f"<p>{self._inline_md(line)}</p>")

        if in_list:
            html_parts.append("</ul>")
        if in_code_block:
            html_parts.append("<pre>" + self._format_code("\n".join(code_block_lines)) + "</pre>")

        return "\n".join(html_parts)

    def _inline_md(self, text: str) -> str:
        text = self._escape_html(text)
        text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
        text = re.sub(r"__(.+?)__", r"<b>\1</b>", text)
        text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
        text = re.sub(r"_(.+?)_", r"<i>\1</i>", text)
        text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
        text = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)
        return text

    def _escape_html(self, text: str) -> str:
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )

    def _format_code(self, text: str) -> str:
        """Escape HTML and convert whitespace to visible elements for xhtml2pdf."""
        escaped = self._escape_html(text)
        # Preserve indentation: leading spaces on each line become &nbsp;
        lines = escaped.split("\n")
        formatted = []
        for line in lines:
            # Count leading spaces and replace with &nbsp;
            stripped = line.lstrip(" ")
            indent_count = len(line) - len(stripped)
            formatted.append("&nbsp;" * indent_count + stripped)
        return "<br/>".join(formatted)

    def _extract_output_text(self, output: dict) -> str:
        otype = output.get("output_type", "")
        if otype == "stream":
            return output.get("text", "")
        elif otype in ("execute_result", "display_data"):
            data = output.get("data", {})
            if "text/plain" in data:
                text = data["text/plain"]
                return text if isinstance(text, str) else "".join(text)
        elif otype == "error":
            return "\n".join(output.get("traceback", []))
        return ""
