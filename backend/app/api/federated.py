import json
from pathlib import Path
from fastapi import APIRouter

router = APIRouter(prefix="/federated", tags=["federated"])

_RESULTS_DIR = Path(__file__).resolve().parents[3] / "federated" / "results"


def _load_json(name: str):
    path = _RESULTS_DIR / name
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


@router.get("/info")
def get_federated_info():
    """Return honest simulation status and latest measured federated results."""
    return {
        "is_simulation": True,
        "notice": "Simulation in this version. Your reports are never used.",
        "task": "4-class OCR line classification (lab_result_row, header, patient_info, noise) on synthetic data.",
        "baseline": _load_json("baseline.json"),
        "fedavg": _load_json("fedavg.json"),
        "dp_experiments": _load_json("dp_experiments.json"),
    }
