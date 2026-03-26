import json
import uuid
from datetime import datetime
from pathlib import Path

from app.config import HISTORY_FILE, APP_DATA_DIR


class HistoryManager:
    def __init__(self, path: Path = None):
        self.path = path or HISTORY_FILE
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.entries: list[dict] = []
        self._load()

    def add(self, input_path: str, output_path: str, status: str, settings: dict):
        entry = {
            "id": str(uuid.uuid4()),
            "input_path": input_path,
            "output_path": output_path,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "settings": {
                "theme": settings.get("pdf_theme", "light"),
                "font_size": settings.get("font_size", 11),
                "orientation": settings.get("orientation", "portrait"),
                "page_size": settings.get("page_size", "A4"),
            },
        }
        self.entries.insert(0, entry)
        self._save()

    def get_all(self) -> list[dict]:
        return self.entries

    def clear(self):
        self.entries = []
        self._save()

    def _load(self):
        if not self.path.exists():
            self.entries = []
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.entries = data.get("entries", [])
        except (json.JSONDecodeError, KeyError):
            self.entries = []

    def _save(self):
        data = {"version": 1, "entries": self.entries}
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)
