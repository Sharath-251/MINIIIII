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
    match = re.search(r"(?<![\d.])(\d+(?:\.\d+)?)(?![\d.])", line)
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
