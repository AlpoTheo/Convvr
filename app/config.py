from pathlib import Path
import os

APP_NAME = "Convrr"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Jupyter Notebook to PDF Converter"
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700
SIDEBAR_WIDTH = 250
SETTINGS_WIDTH = 280

MAX_FILE_SIZE_MB = 50
SUPPORTED_EXTENSIONS = [".ipynb"]

APP_DATA_DIR = Path(os.path.expanduser("~")) / ".convrr"
HISTORY_FILE = APP_DATA_DIR / "history.json"
SETTINGS_FILE = APP_DATA_DIR / "settings.json"

DEFAULT_OUTPUT_DIR = Path(os.path.expanduser("~")) / "Documents"

DEFAULT_SETTINGS = {
    "pdf_theme": "light",
    "font_size": 11,
    "orientation": "portrait",
    "page_size": "A4",
    "output_dir": str(DEFAULT_OUTPUT_DIR),
    "app_theme": "dark",
    "template": "minimalist",
    "output_format": "PDF",
}

PAGE_SIZES = ["A4", "Letter", "Legal"]
FONT_SIZES = list(range(8, 17))
ORIENTATIONS = ["portrait", "landscape"]
PDF_THEMES = ["light", "dark"]
OUTPUT_FORMATS = ["PDF", "HTML", "Markdown"]

TEMPLATES = {
    "minimalist": {
        "name": "Minimalist",
        "description": "Temiz ve sade",
        "header_color": "#333333",
        "accent_color": "#2980b9",
        "code_border": "1px solid #ddd",
        "table_header_bg": "#f0f0f0",
        "table_header_fg": "#333333",
        "font_family": "Helvetica, Arial, sans-serif",
    },
    "academic": {
        "name": "Akademik",
        "description": "Akademik makale tarzi",
        "header_color": "#1a1a2e",
        "accent_color": "#16213e",
        "code_border": "1px solid #ccc",
        "table_header_bg": "#1a1a2e",
        "table_header_fg": "#ffffff",
        "font_family": "Times, 'Times New Roman', serif",
    },
    "corporate": {
        "name": "Kurumsal",
        "description": "Profesyonel is sunumu",
        "header_color": "#2c3e50",
        "accent_color": "#3498db",
        "code_border": "2px solid #3498db",
        "table_header_bg": "#2c3e50",
        "table_header_fg": "#ecf0f1",
        "font_family": "Helvetica, Arial, sans-serif",
    },
    "colorful": {
        "name": "Renkli",
        "description": "Canli ve dikkat cekici",
        "header_color": "#e74c3c",
        "accent_color": "#f39c12",
        "code_border": "2px solid #e74c3c",
        "table_header_bg": "#e74c3c",
        "table_header_fg": "#ffffff",
        "font_family": "Helvetica, Arial, sans-serif",
    },
}
