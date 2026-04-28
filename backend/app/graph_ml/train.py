from __future__ import annotations

import argparse
from pathlib import Path

import torch
from torch import nn
from torch_geometric.loader import LinkNeighborLoader

from app.graph_ml.dataset import build_historical_data, load_events_jsonl
from app.graph_ml.model import FraudGraphSAGE


class FocalBinaryLoss(nn.Module):
    def __init__(self, pos_weight: torch.Tensor, alpha: float = 0.75, gamma: float = 2.0) -> None:
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
        self.bce = nn.BCEWithLogitsLoss(pos_weight=pos_weight, reduction="none")

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        bce = self.bce(logits, targets)
        probabilities = torch.sigmoid(logits)
        focal_factor = torch.where(targets == 1, 1 - probabilities, probabilities)
        return (self.alpha * focal_factor.pow(self.gamma) * bce).mean()


def train(dataset_path: Path, output_path: Path, epochs: int, batch_size: int) -> None:
    events = load_events_jsonl(dataset_path)
    data = build_historical_data(events)

    positive_edges = data.edge_label.sum().item()
    negative_edges = max(data.edge_label.numel() - positive_edges, 1.0)
    pos_weight = torch.tensor([negative_edges / max(positive_edges, 1.0)], dtype=torch.float32)

    loader = LinkNeighborLoader(
        data=data,
        num_neighbors=[24, 12],
        edge_label_index=data.edge_label_index,
        edge_label=data.edge_label,
        neg_sampling_ratio=2.0,
        batch_size=batch_size,
        shuffle=True,
    )

    model = FraudGraphSAGE(in_channels=data.num_node_features)
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4)
    loss_fn = FocalBinaryLoss(pos_weight=pos_weight)

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        for batch in loader:
            optimizer.zero_grad()
            logits = model(batch.x, batch.edge_index, batch.edge_label_index)
            loss = loss_fn(logits, batch.edge_label.float())
            loss.backward()
            optimizer.step()
            running_loss += loss.item()

        average_loss = running_loss / max(len(loader), 1)
        print(f"epoch={epoch} loss={average_loss:.4f}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "state_dict": model.state_dict(),
            "model_kwargs": {
                "in_channels": data.num_node_features,
                "hidden_channels": 96,
                "num_layers": 3,
                "dropout": 0.2,
            },
        },
        output_path,
    )
    print(f"checkpoint saved to {output_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a GraphSAGE model for transaction-edge fraud scoring.")
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/events.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/models/fraud_graphsage.pt"))
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=64)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    train(args.dataset, args.output, args.epochs, args.batch_size)


if __name__ == "__main__":
    main()
