from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from secure_agg import mask_updates


def test_pairwise_masks_cancel_in_sum():
    raw = [np.ones((4, 4), dtype=np.float32) * (i + 1) for i in range(5)]
    masked = mask_updates(raw, seed=99)

    for r, m in zip(raw, masked):
        assert not np.allclose(r, m)

    raw_sum = np.sum(raw, axis=0)
    masked_sum = np.sum(masked, axis=0)
    assert np.allclose(raw_sum, masked_sum, atol=1e-4)
