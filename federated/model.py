import torch
import torch.nn as nn


class OCRLineMLP(nn.Module):
    """Small 2-layer MLP compatible with Opacus DP-SGD."""

    def __init__(self, input_dim: int = 512, hidden_dim: int = 128, num_classes: int = 4) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)
