import os
import subprocess
import sys
import threading
import customtkinter as ctk
from pathlib import Path

from app.config import APP_NAME, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT, DEFAULT_SETTINGS
from app.ui.status_bar import StatusBar


class Application(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(900, 500)

        # Set window icon
        icon_path = Path(__file__).parent / "assets" / "icon.ico"
        if icon_path.exists():
            try:
                self.iconbitmap(str(icon_path))
            except Exception:
                pass

        ctk.set_appearance_mode(DEFAULT_SETTINGS["app_theme"])
        ctk.set_default_color_theme("blue")

        self._last_output_path = None

        self._setup_layout()
        self._create_widgets()

    def _setup_layout(self):
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0)

    def _create_widgets(self):
        # Top bar
        self.top_bar = ctk.CTkFrame(self, height=50)
        self.top_bar.grid(row=0, column=0, columnspan=3, sticky="ew", padx=5, pady=(5, 0))
        self.top_bar.grid_columnconfigure(1, weight=1)
        self.top_bar.grid_propagate(False)

        # Logo + Title
        self.title_label = ctk.CTkLabel(
            self.top_bar, text=f"  {APP_NAME}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#3498db",
        )
        self.title_label.grid(row=0, column=0, padx=(10, 0), pady=10, sticky="w")

        self.version_label = ctk.CTkLabel(
            self.top_bar, text=f"v{APP_VERSION}",
            font=ctk.CTkFont(size=10),
            text_color="gray",
        )
        self.version_label.grid(row=0, column=1, padx=5, pady=10, sticky="w")

        # Open last PDF button (hidden initially)
        self.open_pdf_btn = ctk.CTkButton(
            self.top_bar, text="Son PDF'i Ac",
            command=self._open_last_output,
            width=120, height=30,
            fg_color="#27ae60", hover_color="#2ecc71",
            font=ctk.CTkFont(size=12),
        )
        self.open_pdf_btn.grid(row=0, column=2, padx=5, pady=10, sticky="e")
        self.open_pdf_btn.grid_remove()

        # Open output folder button
        self.open_folder_btn = ctk.CTkButton(
            self.top_bar, text="Klasoru Ac",
            command=self._open_output_folder,
            width=100, height=30,
            fg_color="#7f8c8d", hover_color="#95a5a6",
            font=ctk.CTkFont(size=12),
        )
        self.open_folder_btn.grid(row=0, column=3, padx=5, pady=10, sticky="e")
        self.open_folder_btn.grid_remove()

        self.theme_btn = ctk.CTkButton(
            self.top_bar, text="Tema", width=80, height=30,
            command=self._toggle_theme
        )
        self.theme_btn.grid(row=0, column=4, padx=(5, 15), pady=10, sticky="e")

        # Status bar
        self.status_bar = StatusBar(self)
        self.status_bar.grid(row=2, column=0, columnspan=3, sticky="ew", padx=5, pady=(0, 5))

        # Core modules
        from app.ui.sidebar import SidebarFrame
        from app.ui.preview_panel import PreviewPanel
        from app.ui.settings_panel import SettingsPanel
        from app.ui.history_panel import HistoryPanel
        from app.core.converter import NotebookConverter
        from app.core.history import HistoryManager

        self.history_manager = HistoryManager()
        self.converter = NotebookConverter()

        self.sidebar = SidebarFrame(
            self,
            on_file_selected=self._on_file_selected,
            on_show_history=self._toggle_history,
        )
        self.sidebar.grid(row=1, column=0, sticky="nsew", padx=(5, 0), pady=5)

        self.preview_panel = PreviewPanel(self)
        self.preview_panel.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

        self.history_panel = HistoryPanel(
            self,
            history_manager=self.history_manager,
            on_close=self._toggle_history,
        )

        self.settings_panel = SettingsPanel(
            self,
            on_convert_selected=self._convert_selected,
            on_convert_all=self._convert_all,
        )
        self.settings_panel.grid(row=1, column=2, sticky="nsew", padx=(0, 5), pady=5)

        self._history_visible = False

    def _toggle_theme(self):
        current = ctk.get_appearance_mode().lower()
        new_mode = "light" if current == "dark" else "dark"
        ctk.set_appearance_mode(new_mode)

    def _on_file_selected(self, file_path: str):
        if file_path:
            self.preview_panel.load_notebook(file_path)

    def _toggle_history(self):
        if self._history_visible:
            self.history_panel.grid_remove()
            self.preview_panel.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
            self._history_visible = False
        else:
            self.preview_panel.grid_remove()
            self.history_panel.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
            self.history_panel.refresh()
            self._history_visible = True

    def _convert_selected(self):
        files = self.sidebar.get_selected_files()
        if not files:
            self.status_bar.set_status("Dosya secilmedi!")
            return
        self._run_conversion(files)

    def _convert_all(self):
        files = self.sidebar.get_all_files()
        if not files:
            self.status_bar.set_status("Dosya yok!")
            return
        self._run_conversion(files)

    def _run_conversion(self, files: list[str]):
        settings = self.settings_panel.get_settings()
        total = len(files)
        output_format = settings.get("output_format", "PDF")
        self.status_bar.update_progress(0, total)

        def convert_thread():
            success_count = 0
            last_output = None
            for i, file_path in enumerate(files):
                filename = Path(file_path).name
                self.after(0, lambda i=i, fn=filename: self.status_bar.update_progress(
                    i, total, f"{i + 1}/{total} donusturuluyor: {fn}"
                ))
                try:
                    output_path = self.converter.convert(file_path, settings)
                    last_output = output_path
                    self.history_manager.add(
                        input_path=file_path,
                        output_path=output_path,
                        status="success",
                        settings=settings,
                    )
                    success_count += 1
                except Exception as e:
                    self.history_manager.add(
                        input_path=file_path,
                        output_path="",
                        status=f"error: {e}",
                        settings=settings,
                    )

            def on_complete():
                self._last_output_path = last_output
                msg = f"Tamamlandi! {success_count}/{total} dosya {output_format} olarak donusturuldu."
                self.status_bar.reset(msg)
                if last_output:
                    self.open_pdf_btn.configure(text=f"Son {output_format}'i Ac")
                    self.open_pdf_btn.grid()
                    self.open_folder_btn.grid()

            self.after(0, on_complete)

        thread = threading.Thread(target=convert_thread, daemon=True)
        thread.start()

    def _open_last_output(self):
        if self._last_output_path and Path(self._last_output_path).exists():
            if sys.platform == "win32":
                os.startfile(self._last_output_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", self._last_output_path])
            else:
                subprocess.run(["xdg-open", self._last_output_path])

    def _open_output_folder(self):
        if self._last_output_path:
            folder = str(Path(self._last_output_path).parent)
            if sys.platform == "win32":
                os.startfile(folder)
            elif sys.platform == "darwin":
                subprocess.run(["open", folder])
            else:
                subprocess.run(["xdg-open", folder])
