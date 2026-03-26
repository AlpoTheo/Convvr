import customtkinter as ctk
import tkinter as tk
from pathlib import Path


class PreviewPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._has_tkinterweb = False
        self._current_file = None

        # Header
        self.header = ctk.CTkLabel(
            self, text="Onizleme", font=ctk.CTkFont(size=14, weight="bold")
        )
        self.header.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        # Try tkinterweb for HTML rendering, fallback to text
        try:
            from tkinterweb import HtmlFrame
            self.html_frame = HtmlFrame(self, messages_enabled=False)
            self.html_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
            self._has_tkinterweb = True
        except ImportError:
            self._build_text_fallback()

        self._show_placeholder()

    def _build_text_fallback(self):
        self.text_widget = ctk.CTkTextbox(
            self, font=ctk.CTkFont(family="Consolas", size=11), wrap="word"
        )
        self.text_widget.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

    def _show_placeholder(self):
        if self._has_tkinterweb:
            placeholder_html = """
            <html><body style="display:flex;justify-content:center;align-items:center;
            height:100vh;margin:0;font-family:Segoe UI,sans-serif;color:#888;
            background:#2b2b2b;">
            <div style="text-align:center;">
                <h2>Notebook Onizleme</h2>
                <p>Soldaki listeden bir notebook secin</p>
            </div>
            </body></html>
            """
            self.html_frame.load_html(placeholder_html)
        else:
            self.text_widget.delete("0.0", "end")
            self.text_widget.insert("0.0", "\n\n\t  Notebook Onizleme\n\n\t  Soldaki listeden bir notebook secin")

    def load_notebook(self, file_path: str):
        self._current_file = file_path
        self.header.configure(text=f"Onizleme: {Path(file_path).name}")

        try:
            from app.core.preview import render_notebook_to_html
            html = render_notebook_to_html(file_path)

            if self._has_tkinterweb:
                self.html_frame.load_html(html)
            else:
                self._show_text_preview(file_path)
        except Exception as e:
            self._show_error(str(e))

    def _show_text_preview(self, file_path: str):
        import json
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                nb = json.load(f)

            lines = []
            for cell in nb.get("cells", []):
                cell_type = cell.get("cell_type", "")
                source = "".join(cell.get("source", []))
                lines.append(f"--- [{cell_type.upper()}] ---")
                lines.append(source)
                lines.append("")

            if hasattr(self, "text_widget"):
                self.text_widget.delete("0.0", "end")
                self.text_widget.insert("0.0", "\n".join(lines))
        except Exception as e:
            self._show_error(str(e))

    def _show_error(self, message: str):
        if self._has_tkinterweb:
            error_html = f"""
            <html><body style="padding:20px;font-family:Segoe UI,sans-serif;color:#e74c3c;">
            <h3>Hata</h3><p>{message}</p>
            </body></html>
            """
            self.html_frame.load_html(error_html)
        elif hasattr(self, "text_widget"):
            self.text_widget.delete("0.0", "end")
            self.text_widget.insert("0.0", f"Hata: {message}")
