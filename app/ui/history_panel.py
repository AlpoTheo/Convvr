import customtkinter as ctk
import os
import subprocess
import sys
from datetime import datetime
from typing import Callable

from app.core.history import HistoryManager


class HistoryPanel(ctk.CTkFrame):
    def __init__(
        self,
        master,
        history_manager: HistoryManager,
        on_close: Callable[[], None] = None,
        **kwargs,
    ):
        super().__init__(master, **kwargs)
        self.history_manager = history_manager
        self.on_close = on_close

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self):
        # Header with close button
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        header_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_frame, text="Donusum Gecmisi",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header_frame, text="Kapat", width=60, height=28,
            command=self._close
        ).grid(row=0, column=1, padx=(5, 0))

        ctk.CTkButton(
            header_frame, text="Temizle", width=70, height=28,
            fg_color="#c0392b", hover_color="#e74c3c",
            command=self._clear_history
        ).grid(row=0, column=2, padx=(5, 0))

        # Scrollable list
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.list_frame.grid_columnconfigure(0, weight=1)

    def refresh(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        entries = self.history_manager.get_all()

        if not entries:
            ctk.CTkLabel(
                self.list_frame, text="Henuz donusum yapilmadi.",
                text_color="gray", font=ctk.CTkFont(size=12)
            ).grid(row=0, column=0, pady=30)
            return

        for i, entry in enumerate(entries):
            self._create_entry_row(i, entry)

    def _create_entry_row(self, index: int, entry: dict):
        row = ctk.CTkFrame(self.list_frame)
        row.grid(row=index, column=0, sticky="ew", pady=2, padx=2)
        row.grid_columnconfigure(1, weight=1)

        # Status indicator
        status = entry.get("status", "unknown")
        color = "#27ae60" if status == "success" else "#e74c3c"
        indicator = ctk.CTkLabel(row, text="●", text_color=color, width=20)
        indicator.grid(row=0, column=0, rowspan=2, padx=5)

        # File name
        input_path = entry.get("input_path", "?")
        filename = os.path.basename(input_path)
        ctk.CTkLabel(
            row, text=filename, font=ctk.CTkFont(size=12, weight="bold"), anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=5)

        # Timestamp and details
        ts = entry.get("timestamp", "")
        try:
            dt = datetime.fromisoformat(ts)
            time_str = dt.strftime("%d.%m.%Y %H:%M")
        except (ValueError, TypeError):
            time_str = ts

        settings = entry.get("settings", {})
        detail = f"{time_str}  |  {settings.get('theme', '?')}  |  {settings.get('page_size', '?')}"
        ctk.CTkLabel(
            row, text=detail, font=ctk.CTkFont(size=10), text_color="gray", anchor="w"
        ).grid(row=1, column=1, sticky="w", padx=5)

        # Open folder button
        output_path = entry.get("output_path", "")
        if output_path and status == "success":
            ctk.CTkButton(
                row, text="Ac", width=40, height=24,
                command=lambda p=output_path: self._open_file_location(p)
            ).grid(row=0, column=2, rowspan=2, padx=5, pady=5)

    def _open_file_location(self, path: str):
        if os.path.exists(path):
            if sys.platform == "win32":
                subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", path])
            else:
                subprocess.Popen(["xdg-open", os.path.dirname(path)])

    def _clear_history(self):
        self.history_manager.clear()
        self.refresh()

    def _close(self):
        if self.on_close:
            self.on_close()
