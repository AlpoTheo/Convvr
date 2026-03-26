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
}

PAGE_SIZES = ["A4", "Letter", "Legal"]
FONT_SIZES = list(range(8, 17))
ORIENTATIONS = ["portrait", "landscape"]
PDF_THEMES = ["light", "dark"]
