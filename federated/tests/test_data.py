from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "data"))

from features import FEATURE_DIM, extract_hashed_ngrams
from generator import (
    corrupt_ocr,
    generate_header,
    generate_lab_row,
    generate_noise,
    generate_patient_info,
)


def test_generators_produce_non_empty_strings():
    rng = random.Random(123)
    assert len(generate_lab_row(rng)) > 3
    assert len(generate_header(rng)) > 3
    assert len(generate_patient_info(rng)) > 3
    assert len(generate_noise(rng)) > 3
    assert isinstance(corrupt_ocr("Hemoglobin 13.5 g/dL", rng, prob=1.0), str)


def test_hashed_ngram_features_shape_and_norm():
    vec = extract_hashed_ngrams("Hemoglobin 13.5 g/dL")
    assert vec.shape == (FEATURE_DIM,)
    assert abs((vec ** 2).sum() - 1.0) < 1e-4
