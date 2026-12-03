import csv
import json
from pathlib import Path
import sys

import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, str(Path(__file__).resolve().parent / "data"))
from features import FEATURE_DIM, extract_hashed_ngrams  # noqa: E402
from model import OCRLineMLP  # noqa: E402

LABELS = ["lab_result_row", "header", "patient_info", "noise"]
LABEL_TO_IDX = {lbl: i for i, lbl in enumerate(LABELS)}


def load_xy(csv_path: Path) -> tuple[np.ndarray, np.ndarray]:
    texts, ys = [], []
    with csv_path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            texts.append(extract_hashed_ngrams(row["text"], dim=FEATURE_DIM))
            ys.append(LABEL_TO_IDX[row["label"]])
    return np.stack(texts), np.array(ys, dtype=np.int64)


def run_baseline(epochs: int = 12, batch_size: int = 32, lr: float = 1e-3, seed: int = 42) -> dict:
    torch.manual_seed(seed)
    root = Path(__file__).resolve().parent
    X, y = load_xy(root / "data" / "synthetic_ocr_lines.csv")

    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=seed, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=seed, stratify=y_temp
    )

    train_loader = DataLoader(
        TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train)),
        batch_size=batch_size,
        shuffle=True,
    )

    model = OCRLineMLP(input_dim=FEATURE_DIM, num_classes=len(LABELS))
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()

    for _ in range(epochs):
        model.train()
        for xb, yb in train_loader:
            opt.zero_grad()
            loss = loss_fn(model(xb), yb)
            loss.backward()
            opt.step()

    model.eval()
    with torch.no_grad():
        logits = model(torch.from_numpy(X_test))
        preds = logits.argmax(dim=1).numpy()

    acc = float(accuracy_score(y_test, preds))
    per_class_f1 = {
        LABELS[i]: float(score)
        for i, score in enumerate(f1_score(y_test, preds, average=None))
    }
    cm = confusion_matrix(y_test, preds).tolist()

    results = {
        "accuracy": round(acc, 4),
        "per_class_f1": {k: round(v, 4) for k, v in per_class_f1.items()},
        "confusion_matrix": cm,
        "labels": LABELS,
        "train_size": len(X_train),
        "val_size": len(X_val),
        "test_size": len(X_test),
    }

    out_path = root / "results" / "baseline.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    res = run_baseline()
    print(json.dumps(res, indent=2))
