import json
from pathlib import Path
from PyQt6.QtCore import QStandardPaths


def get_data_path() -> Path:
    loc = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
    d = Path(loc)
    d.mkdir(parents=True, exist_ok=True)
    return d / 'data.json'


def load_records() -> list:
    p = get_data_path()
    if not p.exists():
        return []
    try:
        with open(p, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_records(records: list) -> None:
    p = get_data_path()
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
