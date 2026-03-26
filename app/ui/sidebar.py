import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
from typing import Callable, Optional

from app.config import SIDEBAR_WIDTH, SUPPORTED_EXTENSIONS


class SidebarFrame(ctk.CTkFrame):
    def __init__(
        self,
        master,
        on_file_selected: Callable[[str], None] = None,
        on_show_history: Callable[[], None] = None,
        **kwargs,
    ):
        super().__init__(master, width=SIDEBAR_WIDTH, **kwargs)
        self.grid_propagate(False)
        self.on_file_selected = on_file_selected
        self.on_show_history = on_show_history

        self.files: list[str] = []
        self.checkboxes: list[tuple[ctk.CTkCheckBox, ctk.BooleanVar]] = []
        self.selected_index: Optional[int] = None

        self._build_ui()
        self._setup_drag_drop()

    def _build_ui(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkLabel(
            self, text="Dosyalar", font=ctk.CTkFont(size=14, weight="bold")
        )
        header.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        # Scrollable file list
        self.file_list_frame = ctk.CTkScrollableFrame(self)
        self.file_list_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.file_list_frame.grid_columnconfigure(0, weight=1)

        # Drop zone (shown when empty)
        self.drop_zone = ctk.CTkFrame(
            self.file_list_frame, fg_color="transparent",
            border_width=2, border_color="gray", corner_radius=10
        )
        self.drop_label = ctk.CTkLabel(
            self.drop_zone,
            text="Dosyalari buraya surukleyin\nveya 'Dosya Ekle' butonuna basin",
            text_color="gray",
            font=ctk.CTkFont(size=11),
            justify="center",
        )
        self.drop_label.pack(padx=10, pady=30)
        self.drop_zone.grid(row=0, column=0, sticky="nsew", pady=10, padx=5)

        # Buttons frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=5)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)

        self.add_btn = ctk.CTkButton(
            btn_frame, text="Dosya Ekle", command=self._add_files, height=32
        )
        self.add_btn.grid(row=0, column=0, padx=2, pady=2, sticky="ew")

        self.remove_btn = ctk.CTkButton(
            btn_frame,
            text="Kaldir",
            command=self._remove_selected,
            height=32,
            fg_color="#c0392b",
            hover_color="#e74c3c",
        )
        self.remove_btn.grid(row=0, column=1, padx=2, pady=2, sticky="ew")

        self.clear_btn = ctk.CTkButton(
            btn_frame,
            text="Temizle",
            command=self._clear_all,
            height=32,
            fg_color="gray",
            hover_color="#7f8c8d",
        )
        self.clear_btn.grid(row=1, column=0, columnspan=2, padx=2, pady=2, sticky="ew")

        # History button
        self.history_btn = ctk.CTkButton(
            self,
            text="Gecmis",
            command=self._show_history,
            height=32,
            fg_color="#8e44ad",
            hover_color="#9b59b6",
        )
        self.history_btn.grid(row=3, column=0, padx=5, pady=(0, 10), sticky="ew")

    def _setup_drag_drop(self):
        """Setup drag and drop using tkinterdnd2 if available, else skip."""
        try:
            # Try to enable DnD on the whole sidebar
            self.drop_target_register("DND_Files")  # type: ignore
            self.dnd_bind("<<Drop>>", self._on_drop)  # type: ignore
        except Exception:
            # tkinterdnd2 not available — drag & drop won't work but app still works
            pass

    def _on_drop(self, event):
        """Handle dropped files."""
        raw = event.data if hasattr(event, "data") else ""
        # Parse paths (may be space-separated, or {path with spaces})
        paths = []
        i = 0
        while i < len(raw):
            if raw[i] == "{":
                end = raw.index("}", i)
                paths.append(raw[i + 1 : end])
                i = end + 2
            elif raw[i] == " ":
                i += 1
            else:
                end = raw.find(" ", i)
                if end == -1:
                    end = len(raw)
                paths.append(raw[i:end])
                i = end + 1

        added = False
        for p in paths:
            p = p.strip()
            if p and Path(p).suffix.lower() in SUPPORTED_EXTENSIONS and p not in self.files:
                self.files.append(p)
                added = True

        if added:
            self._refresh_list()

    def add_files_external(self, file_paths: list[str]):
        """Add files programmatically (used by drag & drop fallback)."""
        for p in file_paths:
            if p not in self.files and Path(p).suffix.lower() in SUPPORTED_EXTENSIONS:
                self.files.append(p)
        self._refresh_list()

    def _add_files(self):
        filetypes = [("Jupyter Notebook", "*.ipynb"), ("Tum Dosyalar", "*.*")]
        paths = filedialog.askopenfilenames(
            title="Notebook Dosyalarini Secin",
            filetypes=filetypes,
        )
        for p in paths:
            if p not in self.files and Path(p).suffix.lower() in SUPPORTED_EXTENSIONS:
                self.files.append(p)
        self._refresh_list()

    def _remove_selected(self):
        to_remove = []
        for i, (cb, var) in enumerate(self.checkboxes):
            if var.get():
                to_remove.append(i)
        for i in reversed(to_remove):
            self.files.pop(i)
        self._refresh_list()

    def _clear_all(self):
        self.files.clear()
        self._refresh_list()

    def _show_history(self):
        if self.on_show_history:
            self.on_show_history()

    def _refresh_list(self):
        for widget in self.file_list_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()

        if not self.files:
            self.drop_zone = ctk.CTkFrame(
                self.file_list_frame, fg_color="transparent",
                border_width=2, border_color="gray", corner_radius=10
            )
            self.drop_label = ctk.CTkLabel(
                self.drop_zone,
                text="Dosyalari buraya surukleyin\nveya 'Dosya Ekle' butonuna basin",
                text_color="gray",
                font=ctk.CTkFont(size=11),
                justify="center",
            )
            self.drop_label.pack(padx=10, pady=30)
            self.drop_zone.grid(row=0, column=0, sticky="nsew", pady=10, padx=5)
            return

        for i, file_path in enumerate(self.files):
            var = ctk.BooleanVar(value=True)
            name = Path(file_path).name

            row_frame = ctk.CTkFrame(self.file_list_frame, fg_color="transparent")
            row_frame.grid(row=i, column=0, sticky="ew", pady=1)
            row_frame.grid_columnconfigure(1, weight=1)

            cb = ctk.CTkCheckBox(
                row_frame, text="", variable=var, width=24, checkbox_width=18, checkbox_height=18
            )
            cb.grid(row=0, column=0, padx=(2, 0))

            label = ctk.CTkLabel(
                row_frame,
                text=name,
                font=ctk.CTkFont(size=11),
                anchor="w",
                cursor="hand2",
            )
            label.grid(row=0, column=1, padx=5, sticky="w")
            label.bind("<Button-1>", lambda e, idx=i: self._on_click(idx))

            self.checkboxes.append((cb, var))

    def _on_click(self, index: int):
        self.selected_index = index
        if self.on_file_selected and index < len(self.files):
            self.on_file_selected(self.files[index])

    def get_selected_files(self) -> list[str]:
        selected = []
        for i, (cb, var) in enumerate(self.checkboxes):
            if var.get() and i < len(self.files):
                selected.append(self.files[i])
        return selected

    def get_all_files(self) -> list[str]:
        return list(self.files)
