import json
from pathlib import Path
import random

_REF_PATH = Path(__file__).resolve().parents[2] / "backend" / "app" / "data" / "reference_ranges.json"

with _REF_PATH.open("r", encoding="utf-8") as f:
    _REF_DATA = json.load(f)


def generate_lab_row(rng: random.Random) -> str:
    """Generate a synthetic lab_result_row line from reference_ranges.json."""
    key = rng.choice(list(_REF_DATA.keys()))
    entry = _REF_DATA[key]
    name_choices = [entry["canonical_name"]] + entry.get("aliases", [])
    name = rng.choice(name_choices)
    low = entry["low"]
    high = entry["high"]
    val = round(rng.uniform(low * 0.6, high * 1.3), 2)
    unit = entry["unit"]
    fmt = rng.choice(
        [
            f"{name} {val} {unit} {low} - {high}",
            f"{name}: {val} {unit} (Ref: {low}-{high})",
            f"{name}   {val}   {unit}   {low} to {high}",
            f"{name} {val} {unit}",
        ]
    )
    return fmt
