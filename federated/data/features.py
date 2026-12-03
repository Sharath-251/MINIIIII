import hashlib
import numpy as np

FEATURE_DIM = 512


def extract_hashed_ngrams(text: str, dim: int = FEATURE_DIM, n_min: int = 2, n_max: int = 4) -> np.ndarray:
    """Convert a text line into a fixed-size L2-normalized hashed character n-gram vector."""
    vec = np.zeros(dim, dtype=np.float32)
    cleaned = f"^{text.lower().strip()}$"
    for n in range(n_min, n_max + 1):
        if len(cleaned) < n:
            continue
        for i in range(len(cleaned) - n + 1):
            gram = cleaned[i : i + n]
            h = int(hashlib.md5(gram.encode("utf-8")).hexdigest(), 16)
            idx = h % dim
            vec[idx] += 1.0
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec /= norm
    return vec
