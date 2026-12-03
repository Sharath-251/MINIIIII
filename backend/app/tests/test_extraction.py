from app.services.extractor import (
    extract_lab_items,
    parse_reference_range,
    parse_test_name,
    parse_unit,
    parse_value,
)


def test_parse_test_name():
    assert parse_test_name("Hemoglobin 13.5 g/dL 12.0 - 16.0") == "Hemoglobin"
    assert parse_test_name("HbA1c 6.1 % 4.0 - 5.6") == "HbA1c"
    assert parse_test_name("   ") is None


def test_parse_value():
    assert parse_value("Hemoglobin 13.5 g/dL") == 13.5
    assert parse_value("WBC Count 7500 cells/uL") == 7500.0
    assert parse_value("No numbers here") is None


def test_parse_unit():
    assert parse_unit("Hemoglobin 13.5 g/dL") == "g/dL"
    assert parse_unit("TSH 2.1 uIU/mL") == "uIU/mL"
    assert parse_unit("No unit 12") is None


def test_parse_reference_range():
    low, high, text = parse_reference_range("Hemoglobin 13.5 g/dL 12.0 - 16.0")
    assert low == 12.0
    assert high == 16.0
    assert text == "12.0 - 16.0"


def test_extract_lab_items_synthetic_report():
    sample = (
        "Hemoglobin 13.5 g/dL 12.0 - 16.0\n"
        "WBC Count 8200 cells/uL 4000 - 11000\n"
        "Platelets 210 10^3/µL 150 - 450\n"
    )
    items = extract_lab_items(sample)
    assert len(items) == 3
    assert items[0]["raw_name"] == "Hemoglobin"
    assert items[0]["value"] == 13.5
    assert items[1]["value"] == 8200.0
