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


def classify_value(
    value: float,
    low: float | None,
    high: float | None,
) -> str:
    """Classify a numeric value as low, normal, borderline, or high."""
    if low is None or high is None:
        return "unknown"
    span = max(high - low, 1e-6)
    borderline_margin = 0.05 * span
    if value < low:
        return "borderline" if value >= (low - borderline_margin) else "low"
    if value > high:
        return "borderline" if value <= (high + borderline_margin) else "high"
    return "normal"


def is_critical(value: float, critical_low: float | None, critical_high: float | None) -> bool:
    """Return True if value breaches critical low or critical high thresholds."""
    if critical_low is not None and value <= critical_low:
        return True
    if critical_high is not None and value >= critical_high:
        return True
    return False


def evaluate_lab_items(items: list[dict]) -> list[dict]:
    """Normalize extracted items and evaluate them against reference ranges."""
    evaluated: list[dict] = []
    for item in items:
        key = normalize_test_name(item["raw_name"])
        ref = REFERENCE_RANGES.get(key) if key else None
        low = ref["low"] if ref else item.get("printed_low")
        high = ref["high"] if ref else item.get("printed_high")
        status = classify_value(item["value"], low, high)
        critical = (
            is_critical(item["value"], ref.get("critical_low"), ref.get("critical_high"))
            if ref
            else False
        )
        if critical:
            status = "critical"
        evaluated.append(
            {
                "test_key": key,
                "name": ref["canonical_name"] if ref else item["raw_name"],
                "value": item["value"],
                "unit": item.get("unit") or (ref["unit"] if ref else None),
                "ref_low": low,
                "ref_high": high,
                "status": status,
                "is_critical": critical,
            }
        )
    return evaluated
