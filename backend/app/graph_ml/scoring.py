from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.graph_ml.dataset import RealtimeGraphSample

try:
    import torch

    from app.graph_ml.model import FraudGraphSAGE

    TORCH_GRAPH_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency in demo mode
    torch = None
    FraudGraphSAGE = Any
    TORCH_GRAPH_AVAILABLE = False


@dataclass(slots=True)
class RiskScoreResult:
    transaction_id: str
    risk_probability: float
    scorer_version: str
    used_fallback: bool
    behavioral_probability: float
    graph_probability: float | None = None
    risk_factors: list[str] = field(default_factory=list)


class HybridRiskScorer:
    def __init__(self, checkpoint_path: Path) -> None:
        self.checkpoint_path = checkpoint_path
        self._model: FraudGraphSAGE | None = None
        self._scorer_version = "graphsage-behavior-fusion-v2"

    def score(self, sample: RealtimeGraphSample) -> RiskScoreResult:
        behavioral_probability, risk_factors = self._behavioral_score(sample)
        if self.checkpoint_path.exists() and TORCH_GRAPH_AVAILABLE:
            graph_probability = self._score_with_model(sample)
            probability = (0.65 * graph_probability) + (0.35 * behavioral_probability)
            return RiskScoreResult(
                transaction_id=sample.transaction_id,
                risk_probability=float(max(min(probability, 0.999), 0.001)),
                scorer_version=self._scorer_version,
                used_fallback=False,
                graph_probability=graph_probability,
                behavioral_probability=behavioral_probability,
                risk_factors=risk_factors,
            )

        return RiskScoreResult(
            transaction_id=sample.transaction_id,
            risk_probability=behavioral_probability,
            scorer_version=f"{self._scorer_version}-behavioral",
            used_fallback=True,
            graph_probability=None,
            behavioral_probability=behavioral_probability,
            risk_factors=risk_factors,
        )

    def _score_with_model(self, sample: RealtimeGraphSample) -> float:
        model = self._load_model(sample.data.num_node_features)
        model.eval()
        with torch.no_grad():
            logits = model(sample.data.x, sample.data.edge_index, sample.data.edge_label_index)
            probability = torch.sigmoid(logits)[0].item()
        return float(max(min(probability, 0.999), 0.001))

    def _load_model(self, in_channels: int) -> FraudGraphSAGE:
        if not TORCH_GRAPH_AVAILABLE:
            raise RuntimeError("Torch graph dependencies are not installed.")
        if self._model is not None:
            return self._model

        checkpoint = torch.load(self.checkpoint_path, map_location="cpu")
        model_kwargs = checkpoint.get("model_kwargs") or {"in_channels": in_channels}
        model = FraudGraphSAGE(**model_kwargs)
        model.load_state_dict(checkpoint["state_dict"])
        self._model = model
        return model

    def _behavioral_score(self, sample: RealtimeGraphSample) -> tuple[float, list[str]]:
        metadata = sample.metadata
        amount_signal = min(math.log1p(metadata["amount"]) / 12, 1.0)
        velocity_signal = min(max(metadata["velocity_5m"], metadata["velocity_1h"] / 3) / 10, 1.0)
        device_signal = min(metadata["shared_device_count"] / 6, 1.0)
        ip_signal = min(metadata["shared_ip_count"] / 6, 1.0)
        density_signal = min(metadata["local_density"] / 4, 1.0)
        cross_border_signal = min(metadata["is_cross_border"], 1.0)
        watchlist_signal = min(metadata["watchlist_hit"], 1.0)
        sanctions_signal = min(metadata["sanctions_country_hit"], 1.0)
        chargeback_signal = min(metadata["chargeback_ratio_90d"] * 4, 1.0)
        trust_signal = 1 - min(max(metadata["device_trust_score"], 0.0), 1.0)
        login_distance_signal = min(metadata["login_distance_km"] / 5000, 1.0)
        failed_login_signal = min(metadata["failed_logins_24h"] / 8, 1.0)
        recipient_age_signal = 1 - min(metadata["recipient_created_hours"] / 720, 1.0)
        balance_drain_signal = min(metadata["amount_to_balance_ratio"], 1.2) / 1.2
        deviation_signal = min(metadata["amount_vs_history_ratio"], 2.0) / 2.0
        source_velocity_signal = min(metadata["source_tx_count"] / 18, 1.0)
        destination_sink_signal = min(metadata["destination_inbound_count"] / 12, 1.0)
        device_overlap_signal = min(metadata["shared_user_count"] / 6, 1.0)
        seed_signal = min(metadata["synthetic_label"], 1.0)

        probability = (
            0.03
            + 0.08 * amount_signal
            + 0.09 * velocity_signal
            + 0.07 * device_signal
            + 0.06 * ip_signal
            + 0.04 * density_signal
            + 0.07 * cross_border_signal
            + 0.10 * trust_signal
            + 0.05 * chargeback_signal
            + 0.05 * login_distance_signal
            + 0.05 * failed_login_signal
            + 0.05 * recipient_age_signal
            + 0.05 * balance_drain_signal
            + 0.05 * deviation_signal
            + 0.04 * source_velocity_signal
            + 0.03 * destination_sink_signal
            + 0.03 * device_overlap_signal
            + 0.07 * watchlist_signal
            + 0.08 * sanctions_signal
            + 0.09 * seed_signal
        )
        probability = float(max(min(probability, 0.995), 0.01))

        risk_factors: list[str] = []
        if velocity_signal >= 0.6:
            risk_factors.append("transaction velocity exceeds the normal behavioral envelope")
        if trust_signal >= 0.65:
            risk_factors.append("device trust score is materially degraded")
        if login_distance_signal >= 0.45:
            risk_factors.append("login geography indicates impossible travel or remote takeover")
        if failed_login_signal >= 0.4:
            risk_factors.append("multiple failed logins preceded the transfer")
        if device_signal >= 0.5 or ip_signal >= 0.5:
            risk_factors.append("shared infrastructure links the transaction to other accounts")
        if recipient_age_signal >= 0.7:
            risk_factors.append("beneficiary account is newly created")
        if balance_drain_signal >= 0.55:
            risk_factors.append("transfer size consumes an unusually high share of available balance")
        if deviation_signal >= 0.6:
            risk_factors.append("amount deviates sharply from the source account baseline")
        if destination_sink_signal >= 0.5:
            risk_factors.append("destination account absorbs funds from many senders")
        if cross_border_signal >= 1.0:
            risk_factors.append("cross-border movement increases money-laundering exposure")
        if watchlist_signal >= 1.0:
            risk_factors.append("watchlist-linked customer or session indicator matched")
        if sanctions_signal >= 1.0:
            risk_factors.append("destination corridor overlaps a sanctions-sensitive geography")
        if seed_signal >= 1.0:
            risk_factors.append("synthetic red-team scenario confirms known fraud pattern")

        if not risk_factors and probability >= 0.7:
            risk_factors.append("graph and behavior signals jointly exceed the alerting threshold")

        return probability, risk_factors
