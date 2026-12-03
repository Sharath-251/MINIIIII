import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.extractor import extract_lab_items  # noqa: E402
from app.services.range_checker import evaluate_lab_items  # noqa: E402


def main() -> None:
    gt_dir = ROOT / "data" / "eval" / "ground_truth"
    gt_files = sorted(gt_dir.glob("*.json"))

    tp = 0
    fp = 0
    fn = 0
    range_correct = 0
    range_total = 0

    for gt_file in gt_files:
        gt = json.loads(gt_file.read_text(encoding="utf-8"))
        text = "\n".join(gt["lines"])
        extracted = evaluate_lab_items(extract_lab_items(text))

        expected_map = {e["test_key"]: e for e in gt["expected"]}
        found_map = {e["test_key"]: e for e in extracted if e["test_key"]}

        for k, exp in expected_map.items():
            if k in found_map and abs(found_map[k]["value"] - exp["value"]) < 1e-3:
                tp += 1
                range_total += 1
                if found_map[k]["status"] == exp["status"]:
                    range_correct += 1
            else:
                fn += 1

        for k in found_map:
            if k not in expected_map:
                fp += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    range_acc = range_correct / range_total if range_total else 0.0

    results = {
        "num_reports": len(gt_files),
        "extraction": {
            "true_positives": tp,
            "false_positives": fp,
            "false_negatives": fn,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        },
        "range_classification": {
            "correct": range_correct,
            "total": range_total,
            "accuracy": round(range_acc, 4),
        },
        "ocr_note": "Tesseract binary not installed in this environment; extraction evaluated on ground-truth lines.",
    }

    out_dir = ROOT / "docs" / "evaluation"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
