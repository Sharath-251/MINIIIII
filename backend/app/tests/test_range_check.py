from app.services.extractor import extract_lab_items
from app.services.range_checker import classify_value, evaluate_lab_items


def test_classify_value():
    assert classify_value(13.5, 12.0, 17.5) == "normal"
    assert classify_value(11.8, 12.0, 17.5) == "borderline"
    assert classify_value(9.0, 12.0, 17.5) == "low"
    assert classify_value(19.0, 12.0, 17.5) == "high"


def test_synthetic_reports_range_check():
    synthetic_reports = [
        "Hb 14.2 g/dL 12.0 - 17.5\nWBC 6500 cells/uL 4000 - 11000",
        "FBS 126 mg/dL 70 - 99\nHbA1c 6.8 % 4.0 - 5.6",
        "Hemoglobin 6.2 g/dL 12.0 - 17.5\nPlatelets 40 10^3/µL 150 - 450",
        "TSH 2.5 uIU/mL 0.4 - 4.5\nVitamin D 18 ng/mL 30 - 100",
    ]

    r1 = evaluate_lab_items(extract_lab_items(synthetic_reports[0]))
    assert r1[0]["status"] == "normal"
    assert r1[1]["status"] == "normal"

    r2 = evaluate_lab_items(extract_lab_items(synthetic_reports[1]))
    assert r2[0]["status"] == "high"
    assert r2[1]["status"] == "high"

    r3 = evaluate_lab_items(extract_lab_items(synthetic_reports[2]))
    assert r3[0]["status"] == "critical"
    assert r3[0]["is_critical"] is True
    assert r3[1]["status"] == "critical"

    r4 = evaluate_lab_items(extract_lab_items(synthetic_reports[3]))
    assert r4[0]["status"] == "normal"
    assert r4[1]["status"] == "low"
