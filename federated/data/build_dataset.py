import csv
from pathlib import Path
import random

from generator import (
    corrupt_ocr,
    generate_header,
    generate_lab_row,
    generate_noise,
    generate_patient_info,
)

LABELS = ["lab_result_row", "header", "patient_info", "noise"]


def build_dataset(
    out_path: Path,
    samples_per_class: int = 500,
    seed: int = 42,
) -> None:
    rng = random.Random(seed)
    rows: list[tuple[str, str]] = []
    generators = {
        "lab_result_row": generate_lab_row,
        "header": generate_header,
        "patient_info": generate_patient_info,
        "noise": generate_noise,
    }
    for label in LABELS:
        gen = generators[label]
        for _ in range(samples_per_class):
            text = corrupt_ocr(gen(rng), rng)
            rows.append((text, label))

    rng.shuffle(rows)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label"])
        writer.writerows(rows)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "synthetic_ocr_lines.csv"
    build_dataset(out)
    print(f"Saved synthetic dataset to {out}")
