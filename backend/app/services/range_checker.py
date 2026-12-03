import json
from pathlib import Path

_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "reference_ranges.json"

with _DATA_PATH.open("r", encoding="utf-8") as f:
    REFERENCE_RANGES: dict = json.load(f)

_ALIAS_MAP: dict[str, str] = {}
for key, entry in REFERENCE_RANGES.items():
    _ALIAS_MAP[key.lower()] = key
    _ALIAS_MAP[entry["canonical_name"].lower()] = key
    for alias in entry.get("aliases", []):
        _ALIAS_MAP[alias.lower()] = key


def normalize_test_name(raw_name: str) -> str | None:
    """Map a raw OCR test name or alias to a canonical reference key."""
    cleaned = raw_name.strip().lower()
    if cleaned in _ALIAS_MAP:
        return _ALIAS_MAP[cleaned]
    for alias, key in _ALIAS_MAP.items():
        if alias in cleaned:
            return key
    return None
