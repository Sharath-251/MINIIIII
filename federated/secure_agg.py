import numpy as np


def generate_pairwise_masks(num_clients: int, shape: tuple[int, ...], seed: int = 42) -> list[np.ndarray]:
    """Generate zero-sum pairwise random masks for num_clients."""
    rng = np.random.default_rng(seed)
    masks = [np.zeros(shape, dtype=np.float32) for _ in range(num_clients)]
    for i in range(num_clients):
        for j in range(i + 1, num_clients):
            r = rng.normal(0.0, 1.0, size=shape).astype(np.float32)
            masks[i] += r
            masks[j] -= r
    return masks


def mask_updates(updates: list[np.ndarray], seed: int = 42) -> list[np.ndarray]:
    """Add zero-sum pairwise masks to each client update."""
    masks = generate_pairwise_masks(len(updates), updates[0].shape, seed=seed)
    return [u + m for u, m in zip(updates, masks)]
