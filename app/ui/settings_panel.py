import customtkinter as ctk
from tkinter import filedialog
from typing import Callable

from app.config import (
    SETTINGS_WIDTH, PAGE_SIZES, FONT_SIZES, ORIENTATIONS, PDF_THEMES,
    DEFAULT_SETTINGS, OUTPUT_FORMATS, TEMPLATES,
)


class SettingsPanel(ctk.CTkFrame):
    def __init__(
        self,
        master,
        on_convert_selected: Callable[[], None] = None,
        on_convert_all: Callable[[], None] = None,
        **kwargs,
    ):
        super().__init__(master, width=SETTINGS_WIDTH, **kwargs)
        self.grid_propagate(False)
        self.on_convert_selected = on_convert_selected
        self.on_convert_all = on_convert_all

        self.output_dir = DEFAULT_SETTINGS["output_dir"]

        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        row = 0

        # Header
        header = ctk.CTkLabel(
            self, text="Ayarlar", font=ctk.CTkFont(size=14, weight="bold")
        )
        header.grid(row=row, column=0, padx=10, pady=(10, 10), sticky="w")
        row += 1

        # Template
        ctk.CTkLabel(self, text="Sablon:", font=ctk.CTkFont(size=12)).grid(
            row=row, column=0, padx=10, sticky="w"
        )
        row += 1
        template_names = [t["name"] for t in TEMPLATES.values()]
        self.template_var = ctk.StringVar(
            value=TEMPLATES[DEFAULT_SETTINGS["template"]]["name"]
        )
        self.template_menu = ctk.CTkOptionMenu(
            self, values=template_names, variable=self.template_var
        )
        self.template_menu.grid(row=row, column=0, padx=10, pady=(0, 8), sticky="ew")
        row += 1

        # Output Format
        ctk.CTkLabel(self, text="Cikti Formati:", font=ctk.CTkFont(size=12)).grid(
            row=row, column=0, padx=10, sticky="w"
        )
        row += 1
        self.format_var = ctk.StringVar(value=DEFAULT_SETTINGS["output_format"])
        format_frame = ctk.CTkFrame(self, fg_color="transparent")
        format_frame.grid(row=row, column=0, padx=10, pady=(0, 8), sticky="ew")
        for i, fmt in enumerate(OUTPUT_FORMATS):
            ctk.CTkRadioButton(
                format_frame, text=fmt, variable=self.format_var, value=fmt, width=70
            ).grid(row=0, column=i, padx=(0, 5))
        row += 1

        # PDF Theme
        ctk.CTkLabel(self, text="PDF Tema:", font=ctk.CTkFont(size=12)).grid(
            row=row, column=0, padx=10, sticky="w"
        )
        row += 1
        self.theme_var = ctk.StringVar(value=DEFAULT_SETTINGS["pdf_theme"])
        self.theme_menu = ctk.CTkOptionMenu(
            self, values=PDF_THEMES, variable=self.theme_var
        )
        self.theme_menu.grid(row=row, column=0, padx=10, pady=(0, 8), sticky="ew")
        row += 1

        # Font Size
        ctk.CTkLabel(self, text="Font Boyutu:", font=ctk.CTkFont(size=12)).grid(
            row=row, column=0, padx=10, sticky="w"
        )
        row += 1
        self.font_size_var = ctk.IntVar(value=DEFAULT_SETTINGS["font_size"])
        font_frame = ctk.CTkFrame(self, fg_color="transparent")
        font_frame.grid(row=row, column=0, padx=10, pady=(0, 8), sticky="ew")
        font_frame.grid_columnconfigure(0, weight=1)

        self.font_slider = ctk.CTkSlider(
            font_frame, from_=8, to=16, number_of_steps=8,
            variable=self.font_size_var, command=self._on_font_change
        )
        self.font_slider.grid(row=0, column=0, sticky="ew")

        self.font_label = ctk.CTkLabel(
            font_frame, text=str(DEFAULT_SETTINGS["font_size"]),
            font=ctk.CTkFont(size=12), width=30
        )
        self.font_label.grid(row=0, column=1, padx=(5, 0))
        row += 1

        # Orientation
        ctk.CTkLabel(self, text="Yonlendirme:", font=ctk.CTkFont(size=12)).grid(
            row=row, column=0, padx=10, sticky="w"
        )
        row += 1
        self.orientation_var = ctk.StringVar(value=DEFAULT_SETTINGS["orientation"])
        orient_frame = ctk.CTkFrame(self, fg_color="transparent")
        orient_frame.grid(row=row, column=0, padx=10, pady=(0, 8), sticky="ew")

        ctk.CTkRadioButton(
            orient_frame, text="Dikey", variable=self.orientation_var, value="portrait"
        ).grid(row=0, column=0, padx=(0, 10))
        ctk.CTkRadioButton(
            orient_frame, text="Yatay", variable=self.orientation_var, value="landscape"
        ).grid(row=0, column=1)
        row += 1

        # Page Size
        ctk.CTkLabel(self, text="Sayfa Boyutu:", font=ctk.CTkFont(size=12)).grid(
            row=row, column=0, padx=10, sticky="w"
        )
        row += 1
        self.page_size_var = ctk.StringVar(value=DEFAULT_SETTINGS["page_size"])
        self.page_menu = ctk.CTkOptionMenu(
            self, values=PAGE_SIZES, variable=self.page_size_var
        )
        self.page_menu.grid(row=row, column=0, padx=10, pady=(0, 8), sticky="ew")
        row += 1

        # Output folder
        ctk.CTkLabel(self, text="Cikti Klasoru:", font=ctk.CTkFont(size=12)).grid(
            row=row, column=0, padx=10, sticky="w"
        )
        row += 1
        self.output_btn = ctk.CTkButton(
            self, text="Gozat...", command=self._browse_output, height=28
        )
        self.output_btn.grid(row=row, column=0, padx=10, pady=(0, 2), sticky="ew")
        row += 1

        self.output_label = ctk.CTkLabel(
            self, text=self._shorten_path(self.output_dir),
            font=ctk.CTkFont(size=10), text_color="gray", anchor="w"
        )
        self.output_label.grid(row=row, column=0, padx=10, pady=(0, 10), sticky="w")
        row += 1

        # Spacer
        spacer = ctk.CTkFrame(self, fg_color="transparent", height=10)
        spacer.grid(row=row, column=0, sticky="ew")
        self.grid_rowconfigure(row, weight=1)
        row += 1

        # Convert buttons
        self.convert_selected_btn = ctk.CTkButton(
            self,
            text="Secilenleri Donustur",
            command=self._on_convert_selected,
            height=38,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#27ae60",
            hover_color="#2ecc71",
        )
        self.convert_selected_btn.grid(row=row, column=0, padx=10, pady=3, sticky="ew")
        row += 1

        self.convert_all_btn = ctk.CTkButton(
            self,
            text="Tumunu Donustur",
            command=self._on_convert_all,
            height=38,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2980b9",
            hover_color="#3498db",
        )
        self.convert_all_btn.grid(row=row, column=0, padx=10, pady=(3, 10), sticky="ew")

    def _on_font_change(self, value):
        self.font_label.configure(text=str(int(value)))

    def _browse_output(self):
        folder = filedialog.askdirectory(
            title="Cikti Klasorunu Secin",
            initialdir=self.output_dir,
        )
        if folder:
            self.output_dir = folder
            self.output_label.configure(text=self._shorten_path(folder))

    def _shorten_path(self, path: str, max_len: int = 35) -> str:
        if len(path) <= max_len:
            return path
        return "..." + path[-(max_len - 3):]

    def _on_convert_selected(self):
        if self.on_convert_selected:
            self.on_convert_selected()

    def _on_convert_all(self):
        if self.on_convert_all:
            self.on_convert_all()

    def _get_template_key(self) -> str:
        selected_name = self.template_var.get()
        for key, tpl in TEMPLATES.items():
            if tpl["name"] == selected_name:
                return key
        return "minimalist"

    def get_settings(self) -> dict:
        return {
            "pdf_theme": self.theme_var.get(),
            "font_size": int(self.font_size_var.get()),
            "orientation": self.orientation_var.get(),
            "page_size": self.page_size_var.get(),
            "output_dir": self.output_dir,
            "template": self._get_template_key(),
            "output_format": self.format_var.get(),
        }
