from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

try:
    import torch
    from torch_geometric.data import Data

    TORCH_GEOMETRIC_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency in demo mode
    torch = None

    class Data:  # type: ignore[override]
        pass

    TORCH_GEOMETRIC_AVAILABLE = False

from app.models.events import TransactionEvent


NODE_TYPES = ("User", "Account", "Device", "IP", "Transaction", "Bank", "Merchant")


@dataclass(slots=True)
class GraphNodeRecord:
    graph_id: int
    entity_id: str
    labels: list[str]
    props: dict[str, object]


@dataclass(slots=True)
class GraphEdgeRecord:
    source_graph_id: int
    target_graph_id: int
    relationship: str
    props: dict[str, object]


@dataclass(slots=True)
class RealtimeGraphSample:
    transaction_id: str
    data: Data
    metadata: dict[str, float]
    label: float


def load_events_jsonl(path: Path) -> list[TransactionEvent]:
    events: list[TransactionEvent] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        events.append(TransactionEvent.model_validate_json(line))
    return events


def build_historical_data(events: list[TransactionEvent]) -> Data:
    if not TORCH_GEOMETRIC_AVAILABLE:
        raise RuntimeError("Torch Geometric is not installed.")
    nodes: dict[str, int] = {}
    node_features: list[list[float]] = []
    graph_edges: list[tuple[int, int]] = []
    edge_labels: list[float] = []
    edge_label_pairs: list[tuple[int, int]] = []

    def ensure_node(entity_id: str, label: str, numeric_payload: dict[str, float]) -> int:
        key = f"{label}:{entity_id}"
        if key in nodes:
            return nodes[key]
        index = len(nodes)
        nodes[key] = index
        node_features.append(_feature_vector(label, numeric_payload, degree=0))
        return index

    for event in events:
        src_user = ensure_node(
            event.source_user_id,
            "User",
            {
                "account_age_hours": event.account_age_hours,
                "watchlist_hit": float(event.watchlist_hit),
            },
        )
        src_account = ensure_node(
            event.source_account_id,
            "Account",
            {
                "velocity_5m": event.velocity_5m,
                "velocity_1h": event.velocity_1h,
                "account_age_hours": event.account_age_hours,
                "available_balance": event.source_available_balance,
            },
        )
        dst_user = ensure_node(event.destination_user_id, "User", {})
        dst_account = ensure_node(
            event.destination_account_id,
            "Account",
            {
                "recipient_created_hours": event.recipient_created_hours,
                "available_balance": event.destination_available_balance,
            },
        )
        src_bank = ensure_node(event.source_bank_id, "Bank", {})
        dst_bank = ensure_node(event.destination_bank_id, "Bank", {})
        device = ensure_node(
            event.device_id,
            "Device",
            {
                "shared_device_count": float(event.shared_device_count),
                "device_trust_score": event.device_trust_score,
            },
        )
        ip = ensure_node(
            event.ip_address,
            "IP",
            {"shared_ip_count": float(event.shared_ip_count)},
        )
        merchant = ensure_node(
            event.merchant_id,
            "Merchant",
            {
                "is_cross_border": float(event.is_cross_border),
            },
        )
        transaction = ensure_node(
            event.transaction_id,
            "Transaction",
            {
                "amount": event.amount,
                "velocity_5m": event.velocity_5m,
                "velocity_1h": event.velocity_1h,
                "chargeback_ratio_90d": event.chargeback_ratio_90d,
                "login_distance_km": event.login_distance_km,
                "failed_logins_24h": float(event.failed_logins_24h),
                "device_trust_score": event.device_trust_score,
                "recipient_created_hours": event.recipient_created_hours,
                "watchlist_hit": float(event.watchlist_hit),
                "sanctions_country_hit": float(event.sanctions_country_hit),
                "is_cross_border": float(event.is_cross_border),
                "available_balance": event.source_available_balance,
                "synthetic_label": event.synthetic_label,
            },
        )

        graph_edges.extend(
            [
                (src_account, src_user),
                (dst_account, dst_user),
                (src_account, src_bank),
                (dst_account, dst_bank),
                (src_user, device),
                (src_user, ip),
                (transaction, src_account),
                (transaction, dst_account),
                (transaction, ip),
                (transaction, merchant),
                (src_account, dst_account),
            ]
        )
        edge_label_pairs.append((src_account, dst_account))
        edge_labels.append(float(event.synthetic_label))

    degrees = _degrees_from_edges(graph_edges)
    node_features = [_replace_degree(features, degrees.get(index, 0)) for index, features in enumerate(node_features)]

    return Data(
        x=torch.tensor(node_features, dtype=torch.float32),
        edge_index=_to_edge_index(graph_edges),
        edge_label_index=_to_edge_index(edge_label_pairs),
        edge_label=torch.tensor(edge_labels, dtype=torch.float32),
    )


def build_realtime_sample(
    transaction_id: str,
    nodes: list[GraphNodeRecord],
    edges: list[GraphEdgeRecord],
    label: float,
    source_entity_id: str,
    target_entity_id: str,
    extra_metadata: dict[str, float] | None = None,
) -> RealtimeGraphSample:
    if not TORCH_GEOMETRIC_AVAILABLE:
        raise RuntimeError("Torch Geometric is not installed.")
    index_by_graph_id = {node.graph_id: position for position, node in enumerate(nodes)}
    source_index = _find_entity_index(nodes, source_entity_id)
    target_index = _find_entity_index(nodes, target_entity_id)

    graph_pairs: list[tuple[int, int]] = []
    for edge in edges:
        if edge.source_graph_id not in index_by_graph_id or edge.target_graph_id not in index_by_graph_id:
            continue
        graph_pairs.append((index_by_graph_id[edge.source_graph_id], index_by_graph_id[edge.target_graph_id]))

    degrees = _degrees_from_edges(graph_pairs)
    feature_matrix = [
        _feature_vector(_primary_label(node.labels), node.props, degrees.get(position, 0))
        for position, node in enumerate(nodes)
    ]

    transfer_props = next(
        (
            edge.props
            for edge in edges
            if edge.relationship == "TRANSFERS_TO"
            and nodes[index_by_graph_id[edge.source_graph_id]].entity_id == source_entity_id
            and nodes[index_by_graph_id[edge.target_graph_id]].entity_id == target_entity_id
        ),
        {},
    )

    metadata = {
        "amount": _safe_float(transfer_props.get("amount")),
        "velocity_5m": _safe_float(transfer_props.get("velocity_5m")),
        "velocity_1h": _safe_float(transfer_props.get("velocity_1h")),
        "shared_device_count": _safe_float(transfer_props.get("shared_device_count")),
        "shared_ip_count": _safe_float(transfer_props.get("shared_ip_count")),
        "device_trust_score": _safe_float(transfer_props.get("device_trust_score")),
        "chargeback_ratio_90d": _safe_float(transfer_props.get("chargeback_ratio_90d")),
        "login_distance_km": _safe_float(transfer_props.get("login_distance_km")),
        "failed_logins_24h": _safe_float(transfer_props.get("failed_logins_24h")),
        "recipient_created_hours": _safe_float(transfer_props.get("recipient_created_hours")),
        "source_available_balance": _safe_float(transfer_props.get("source_available_balance")),
        "destination_available_balance": _safe_float(transfer_props.get("destination_available_balance")),
        "watchlist_hit": _safe_float(transfer_props.get("watchlist_hit")),
        "sanctions_country_hit": _safe_float(transfer_props.get("sanctions_country_hit")),
        "is_cross_border": _safe_float(transfer_props.get("is_cross_border")),
        "synthetic_label": _safe_float(transfer_props.get("synthetic_label")),
        "local_density": len(graph_pairs) / max(len(nodes), 1),
    }
    if extra_metadata:
        metadata.update(extra_metadata)

    data = Data(
        x=torch.tensor(feature_matrix, dtype=torch.float32),
        edge_index=_to_edge_index(graph_pairs),
        edge_label_index=torch.tensor([[source_index], [target_index]], dtype=torch.long),
        edge_label=torch.tensor([label], dtype=torch.float32),
    )
    data.transaction_id = transaction_id
    data.node_entity_ids = [node.entity_id for node in nodes]
    data.node_labels = [_primary_label(node.labels) for node in nodes]

    return RealtimeGraphSample(transaction_id=transaction_id, data=data, label=label, metadata=metadata)


def _find_entity_index(nodes: list[GraphNodeRecord], entity_id: str) -> int:
    for index, node in enumerate(nodes):
        if node.entity_id == entity_id:
            return index
    raise ValueError(f"Entity {entity_id} not present in graph sample.")


def _feature_vector(label: str, props: dict[str, object], degree: int) -> list[float]:
    type_vector = [1.0 if label == node_type else 0.0 for node_type in NODE_TYPES]
    amount = math.log1p(max(_safe_float(props.get("amount")), 0.0)) / 12
    velocity_5m = min(_safe_float(props.get("velocity_5m")) / 20, 1.0)
    velocity_1h = min(_safe_float(props.get("velocity_1h")) / 40, 1.0)
    shared_device = min(_safe_float(props.get("shared_device_count")) / 10, 1.0)
    shared_ip = min(_safe_float(props.get("shared_ip_count")) / 10, 1.0)
    device_trust_inverse = 1 - min(max(_safe_float(props.get("device_trust_score")), 0.0), 1.0)
    account_age = min(_safe_float(props.get("account_age_hours")) / 720, 1.0)
    recipient_age_inverse = 1 - min(_safe_float(props.get("recipient_created_hours")) / 720, 1.0)
    available_balance = min(math.log1p(max(_safe_float(props.get("available_balance")), 0.0)) / 14, 1.0)
    chargeback_ratio = min(_safe_float(props.get("chargeback_ratio_90d")) * 4, 1.0)
    login_distance = min(_safe_float(props.get("login_distance_km")) / 5000, 1.0)
    failed_logins = min(_safe_float(props.get("failed_logins_24h")) / 10, 1.0)
    watchlist_hit = min(_safe_float(props.get("watchlist_hit")), 1.0)
    sanctions_hit = min(_safe_float(props.get("sanctions_country_hit")), 1.0)
    cross_border = min(_safe_float(props.get("is_cross_border")), 1.0)
    prior_risk = min(_safe_float(props.get("risk_score")), 1.0)
    degree_feature = min(float(degree) / 12, 1.0)
    synthetic_label = min(_safe_float(props.get("synthetic_label")), 1.0)
    return type_vector + [
        amount,
        velocity_5m,
        velocity_1h,
        shared_device,
        shared_ip,
        device_trust_inverse,
        account_age,
        recipient_age_inverse,
        available_balance,
        chargeback_ratio,
        login_distance,
        failed_logins,
        watchlist_hit,
        sanctions_hit,
        cross_border,
        prior_risk,
        degree_feature,
        synthetic_label,
    ]


def _primary_label(labels: list[str]) -> str:
    for node_type in NODE_TYPES:
        if node_type in labels:
            return node_type
    return labels[0] if labels else "Entity"


def _degrees_from_edges(edges: list[tuple[int, int]]) -> dict[int, int]:
    degrees: dict[int, int] = {}
    for source, target in edges:
        degrees[source] = degrees.get(source, 0) + 1
        degrees[target] = degrees.get(target, 0) + 1
    return degrees


def _replace_degree(features: list[float], degree: int) -> list[float]:
    output = list(features)
    output[-2] = min(float(degree) / 12, 1.0)
    return output


def _to_edge_index(edges: list[tuple[int, int]]) -> torch.Tensor:
    if not edges:
        return torch.empty((2, 0), dtype=torch.long)
    return torch.tensor([[source for source, _ in edges], [target for _, target in edges]], dtype=torch.long)


def _safe_float(value: object) -> float:
    if value is None:
        return 0.0
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return 0.0
    return 0.0
