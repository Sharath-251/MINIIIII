from pathlib import Path


def test_federated_never_imports_backend_models_or_db():
    fed_dir = Path(__file__).resolve().parents[3] / "federated"
    forbidden = ["app.models", "app.core.database", "medilens.db"]
    for py_file in fed_dir.rglob("*.py"):
        if "venv" in py_file.parts:
            continue
        content = py_file.read_text(encoding="utf-8", errors="ignore")
        for term in forbidden:
            assert term not in content, f"Forbidden reference '{term}' found in {py_file}"
