import json
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFilter

SYNTHETIC_REPORTS = [
    {
        "id": "report_01",
        "lines": [
            "Hemoglobin 13.5 g/dL 12.0 - 17.5",
            "WBC Count 7200 cells/uL 4000 - 11000",
            "Platelet Count 240 10^3/µL 150 - 450",
        ],
        "expected": [
            {"test_key": "hemoglobin", "value": 13.5, "status": "normal"},
            {"test_key": "wbc", "value": 7200.0, "status": "normal"},
            {"test_key": "platelets", "value": 240.0, "status": "normal"},
        ],
    },
    {
        "id": "report_02",
        "lines": [
            "FBS 132 mg/dL 70 - 99",
            "HbA1c 6.9 % 4.0 - 5.6",
            "Total Cholesterol 225 mg/dL 125 - 200",
        ],
        "expected": [
            {"test_key": "glucose_fasting", "value": 132.0, "status": "high"},
            {"test_key": "hba1c", "value": 6.9, "status": "high"},
            {"test_key": "total_cholesterol", "value": 225.0, "status": "high"},
        ],
    },
    {
        "id": "report_03",
        "lines": [
            "Hemoglobin 6.5 g/dL 12.0 - 17.5",
            "Platelets 45 10^3/µL 150 - 450",
        ],
        "expected": [
            {"test_key": "hemoglobin", "value": 6.5, "status": "critical"},
            {"test_key": "platelets", "value": 45.0, "status": "critical"},
        ],
    },
    {
        "id": "report_04",
        "lines": [
            "TSH 2.1 uIU/mL 0.4 - 4.5",
            "Vitamin D 19 ng/mL 30 - 100",
            "Vitamin B12 310 pg/mL 200 - 900",
        ],
        "expected": [
            {"test_key": "tsh", "value": 2.1, "status": "normal"},
            {"test_key": "vitamin_d", "value": 19.0, "status": "low"},
            {"test_key": "vitamin_b12", "value": 310.0, "status": "normal"},
        ],
    },
    {
        "id": "report_05",
        "lines": [
            "SGPT 68 U/L 7 - 56",
            "SGOT 42 U/L 10 - 40",
            "Creatinine 1.0 mg/dL 0.6 - 1.3",
        ],
        "expected": [
            {"test_key": "alt", "value": 68.0, "status": "high"},
            {"test_key": "ast", "value": 42.0, "status": "high"},
            {"test_key": "creatinine", "value": 1.0, "status": "normal"},
        ],
    },
]


def main() -> None:
    rng = random.Random(42)
    out_dir = Path(__file__).resolve().parent
    img_dir = out_dir / "images"
    gt_dir = out_dir / "ground_truth"
    img_dir.mkdir(parents=True, exist_ok=True)
    gt_dir.mkdir(parents=True, exist_ok=True)

    for rep in SYNTHETIC_REPORTS:
        img = Image.new("RGB", (900, 400), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.text((40, 30), "SYNTHETIC LAB REPORT (NO PHI)", fill=(20, 20, 20))
        y = 90
        for line in rep["lines"]:
            draw.text((40, y), line, fill=(0, 0, 0))
            y += 50

        angle = rng.uniform(-1.5, 1.5)
        img = img.rotate(angle, fillcolor=(255, 255, 255))
        if rng.random() < 0.5:
            img = img.filter(ImageFilter.GaussianBlur(radius=0.5))

        img.save(img_dir / f"{rep['id']}.png")
        (gt_dir / f"{rep['id']}.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")

    print(f"Generated {len(SYNTHETIC_REPORTS)} synthetic eval reports in {out_dir}")


if __name__ == "__main__":
    main()
