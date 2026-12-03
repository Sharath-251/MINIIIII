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


_HOSPITALS = [
    "City General Hospital",
    "Sunrise Diagnostics",
    "Metro Clinical Lab",
    "Apollo Health Center",
    "GreenValley Medical Lab",
]

_PANELS = [
    "Complete Blood Count (CBC)",
    "Lipid Profile",
    "Liver Function Test (LFT)",
    "Thyroid Panel",
    "Comprehensive Metabolic Panel",
]


def generate_header(rng: random.Random) -> str:
    """Generate a synthetic header line."""
    year = rng.randint(2022, 2026)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    return rng.choice(
        [
            rng.choice(_HOSPITALS),
            rng.choice(_PANELS),
            f"Report Date: {year}-{month:02d}-{day:02d}",
            "TEST NAME   RESULT   UNIT   REFERENCE RANGE",
            "LABORATORY INVESTIGATION REPORT",
        ]
    )


_NAMES = ["Aarav Sharma", "Priya Nair", "John Doe", "Meera Patel", "Rohan Verma", "Ananya Iyer"]


def generate_patient_info(rng: random.Random) -> str:
    """Generate a synthetic patient_info line."""
    name = rng.choice(_NAMES)
    age = rng.randint(18, 82)
    sex = rng.choice(["M", "F", "Male", "Female"])
    pid = rng.randint(100000, 999999)
    return rng.choice(
        [
            f"Patient Name: {name}",
            f"Age/Sex: {age} Years / {sex}",
            f"Patient ID: PT-{pid}",
            f"Name: {name}   Age: {age}   Gender: {sex}",
            f"Referred By: Dr. {rng.choice(['K. Rao', 'S. Menon', 'A. Gupta'])}",
        ]
    )


_NOISE_LINES = [
    "Page 1 of 2",
    "*** End of Report ***",
    "----------------------------------------",
    "Note: Please correlate clinically.",
    "Sample collected at home.",
    "Barcode: ||| || ||| |||| |",
    "Printed on: 10:45 AM",
]


def generate_noise(rng: random.Random) -> str:
    """Generate a synthetic noise line."""
    return rng.choice(_NOISE_LINES)


def corrupt_ocr(text: str, rng: random.Random, prob: float = 0.25) -> str:
    """Apply realistic OCR-style corruption: swapped chars, extra spaces, dropped symbols."""
    if rng.random() > prob:
        return text
    chars = list(text)
    if len(chars) > 4:
        idx = rng.randint(1, len(chars) - 2)
        op = rng.choice(["swap", "space", "drop"])
        if op == "swap":
            chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
        elif op == "space":
            chars.insert(idx, " ")
        elif op == "drop":
            chars.pop(idx)
    return "".join(chars)
