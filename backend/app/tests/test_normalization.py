from app.services.range_checker import normalize_test_name


def test_hemoglobin_aliases():
    assert normalize_test_name("Hb") == "hemoglobin"
    assert normalize_test_name("Hgb") == "hemoglobin"
    assert normalize_test_name("Haemoglobin") == "hemoglobin"
    assert normalize_test_name("Hemoglobin") == "hemoglobin"


def test_other_common_aliases():
    assert normalize_test_name("FBS") == "glucose_fasting"
    assert normalize_test_name("SGPT") == "alt"
    assert normalize_test_name("SGOT") == "ast"
    assert normalize_test_name("Vit B12") == "vitamin_b12"
    assert normalize_test_name("Unknown Custom Test") is None
