import re


def parse_test_name(line: str) -> str | None:
    """Extract a candidate lab test name from the start of an OCR line."""
    cleaned = line.strip()
    if not cleaned:
        return None
    match = re.match(r"^([A-Za-z][A-Za-z0-9\s/().-]{1,40}?)\s+(?=\d)", cleaned)
    if not match:
        return None
    return match.group(1).strip(" :-")


def parse_value(line: str) -> float | None:
    """Extract the primary numeric result value from an OCR line."""
    name = parse_test_name(line)
    rest = line[len(name):] if name else line
    match = re.search(r"(?<![\d.])(\d+(?:\.\d+)?)(?![\d.])", rest)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


UNIT_PATTERN = re.compile(
    r"\b(g/dL|mg/dL|mmol/L|µIU/mL|uIU/mL|mIU/L|U/L|IU/L|pg/mL|ng/mL|ng/dL|%|cells/µL|cells/uL|10\^3/µL|10\^6/µL|K/uL|M/uL|million/µL|lakhs/cumm|cumm)\b",
    re.IGNORECASE,
)


def parse_unit(line: str) -> str | None:
    """Extract a lab measurement unit from an OCR line."""
    match = UNIT_PATTERN.search(line)
    return match.group(1) if match else None


def parse_reference_range(line: str) -> tuple[float | None, float | None, str | None]:
    """Extract a printed reference range like '12.0 - 16.0' from an OCR line."""
    match = re.search(r"(\d+(?:\.\d+)?)\s*[-–to]+\s*(\d+(?:\.\d+)?)", line)
    if not match:
        return None, None, None
    try:
        low = float(match.group(1))
        high = float(match.group(2))
        return low, high, f"{low} - {high}"
    except ValueError:
        return None, None, None


def extract_lab_items(ocr_text: str) -> list[dict]:
    """Parse structured lab test items from raw OCR text."""
    items: list[dict] = []
    for raw_line in ocr_text.splitlines():
        name = parse_test_name(raw_line)
        value = parse_value(raw_line)
        if not name or value is None:
            continue
        unit = parse_unit(raw_line)
        ref_low, ref_high, ref_text = parse_reference_range(raw_line)
        items.append(
            {
                "raw_name": name,
                "value": value,
                "unit": unit,
                "printed_range": ref_text,
                "printed_low": ref_low,
                "printed_high": ref_high,
            }
        )
    return items
