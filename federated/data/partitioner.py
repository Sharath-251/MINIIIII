import numpy as np


def dirichlet_partition(
    y: np.ndarray,
    num_clients: int = 10,
    alpha: float = 0.5,
    seed: int = 42,
) -> list[np.ndarray]:
    """Partition sample indices across num_clients using a Dirichlet distribution."""
    rng = np.random.default_rng(seed)
    num_classes = int(y.max()) + 1
    client_indices: list[list[int]] = [[] for _ in range(num_clients)]

    for c in range(num_classes):
        idx_c = np.where(y == c)[0]
        rng.shuffle(idx_c)
        proportions = rng.dirichlet(np.repeat(alpha, num_clients))
        splits = (np.cumsum(proportions) * len(idx_c)).astype(int)[:-1]
        for client_id, chunk in enumerate(np.split(idx_c, splits)):
            client_indices[client_id].extend(chunk.tolist())

    return [np.array(idxs, dtype=np.int64) for idxs in client_indices]
