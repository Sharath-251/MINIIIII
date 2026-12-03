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
