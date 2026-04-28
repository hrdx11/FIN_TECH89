from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

try:
    from gqlalchemy import Memgraph
except ModuleNotFoundError:  # pragma: no cover - optional dependency in demo mode
    Memgraph = None

from app.core.config import Settings
from app.graph_ml.dataset import (
    GraphEdgeRecord,
    GraphNodeRecord,
    RealtimeGraphSample,
    build_realtime_sample,
)
from app.models.events import (
    AlertSummary,
    DashboardLink,
    DashboardNode,
    DashboardResponse,
    DashboardSummary,
    InvestigationResponse,
    ScenarioSummary,
    TransactionFeedItem,
)


class MemgraphRepository:
    def __init__(self, settings: Settings) -> None:
        if Memgraph is None:
            raise RuntimeError("gqlalchemy is not installed.")
        self.settings = settings
        self.client = Memgraph(
            host=settings.memgraph_host,
            port=settings.memgraph_port,
            username=settings.memgraph_username or None,
            password=settings.memgraph_password or None,
        )

    def healthcheck(self) -> str:
        try:
            rows = list(self.client.execute_and_fetch("RETURN 'ok' AS status;"))
            return rows[0]["status"] if rows else "unknown"
        except Exception:
            return "down"

    def fetch_dashboard(self) -> DashboardResponse:
        nodes = self._fetch_dashboard_nodes()
        links = self._fetch_dashboard_links()
        alerts = self._fetch_alert_summaries()
        transactions = self.fetch_recent_transactions()
        scenario_mix = self._fetch_scenario_mix()
        summary = self._fetch_summary()
        return DashboardResponse(
            summary=summary,
            nodes=nodes,
            links=links,
            alerts=alerts,
            transactions=transactions,
            scenario_mix=scenario_mix,
            updated_at=datetime.now(tz=UTC).isoformat(),
        )

    def fetch_recent_transactions(self, limit: int = 24) -> list[TransactionFeedItem]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction)
                OPTIONAL MATCH (tx)-[:ORIGIN_ACCOUNT]->(src:Account)
                OPTIONAL MATCH (tx)-[:DESTINATION_ACCOUNT]->(dst:Account)
                OPTIONAL MATCH (src)-[:HELD_AT]->(src_bank:Bank)
                OPTIONAL MATCH (dst)-[:HELD_AT]->(dst_bank:Bank)
                OPTIONAL MATCH (alert:RiskAlert)-[:TARGETS]->(tx)
                RETURN
                    tx.id AS transaction_id,
                    tx.event_ts AS event_ts,
                    coalesce(tx.amount, 0.0) AS amount,
                    coalesce(tx.currency, 'USD') AS currency,
                    src.id AS source_account_id,
                    dst.id AS destination_account_id,
                    src_bank.name AS source_bank_name,
                    dst_bank.name AS destination_bank_name,
                    tx.merchant_name AS merchant_name,
                    coalesce(tx.merchant_category, 'unknown') AS merchant_category,
                    coalesce(tx.channel, 'unknown') AS channel,
                    coalesce(tx.payment_rail, 'unknown') AS payment_rail,
                    coalesce(tx.scenario, 'unknown') AS scenario,
                    coalesce(tx.risk_score, 0.0) AS risk_score,
                    coalesce(tx.risk_bucket, 'normal') AS risk_bucket,
                    CASE WHEN alert.id IS NULL THEN 'clear' ELSE 'under_review' END AS status,
                    coalesce(tx.is_cross_border, false) AS is_cross_border,
                    alert.id AS alert_id
                ORDER BY tx.event_ts DESC
                LIMIT $limit;
                """,
                {"limit": limit},
            )
        )
        return [TransactionFeedItem(**row) for row in rows]

    def fetch_alert(self, alert_id: str) -> InvestigationResponse | None:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (alert:RiskAlert {id: $alert_id})-[:TARGETS]->(tx:Transaction)
                OPTIONAL MATCH (tx)-[:ORIGIN_ACCOUNT]->(src:Account)
                OPTIONAL MATCH (tx)-[:DESTINATION_ACCOUNT]->(dst:Account)
                OPTIONAL MATCH (tx)-[]-(neighbor)
                RETURN
                    properties(alert) AS alert_props,
                    tx.id AS transaction_id,
                    properties(tx) AS tx_props,
                    src.id AS source_account_id,
                    dst.id AS destination_account_id,
                    collect(DISTINCT {
                        id: coalesce(neighbor.id, neighbor.address, toString(id(neighbor))),
                        labels: labels(neighbor),
                        props: properties(neighbor)
                    })[0..12] AS neighbors
                LIMIT 1;
                """,
                {"alert_id": alert_id},
            )
        )
        if not rows:
            return None

        row = rows[0]
        alert_props = row.get("alert_props") or {}
        tx_props = row.get("tx_props") or {}
        return InvestigationResponse(
            alert_id=alert_id,
            transaction_id=row["transaction_id"],
            risk_score=float(alert_props.get("risk_score", 0.0)),
            status=str(alert_props.get("status", "open")),
            report=str(alert_props.get("report", "No report has been generated yet.")),
            evidence=alert_props.get("evidence"),
            risk_factors=self._split_risk_factors(alert_props.get("risk_factors")),
            transaction_details={
                "source_account_id": row.get("source_account_id"),
                "destination_account_id": row.get("destination_account_id"),
                **{key: self._serialize(value) for key, value in tx_props.items()},
            },
            related_entities=row.get("neighbors") or [],
            updated_at=alert_props.get("updated_at"),
        )

    def fetch_pending_transactions(self, limit: int = 12) -> list[str]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction)
                WHERE tx.risk_score IS NULL
                RETURN tx.id AS id
                ORDER BY tx.event_ts DESC
                LIMIT $limit;
                """,
                {"limit": limit},
            )
        )
        return [row["id"] for row in rows]

    def fetch_transaction_score(self, transaction_id: str) -> float | None:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction {id: $transaction_id})
                RETURN tx.risk_score AS risk_score
                LIMIT 1;
                """,
                {"transaction_id": transaction_id},
            )
        )
        if not rows:
            return None
        risk_score = rows[0].get("risk_score")
        return None if risk_score is None else float(risk_score)

    def fetch_transaction_risk_factors(self, transaction_id: str) -> list[str]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction {id: $transaction_id})
                RETURN tx.risk_factors AS risk_factors
                LIMIT 1;
                """,
                {"transaction_id": transaction_id},
            )
        )
        if not rows:
            return []
        return self._split_risk_factors(rows[0].get("risk_factors"))

    def fetch_realtime_sample(self, transaction_id: str, hop_depth: int) -> RealtimeGraphSample | None:
        edge_row = self._fetch_transfer_target(transaction_id)
        if edge_row is None:
            return None

        nodes = self._fetch_local_nodes(transaction_id, hop_depth)
        edges = self._fetch_local_edges(transaction_id, hop_depth)
        if not nodes or not edges:
            return None

        behavior = self._fetch_behavioral_profile(transaction_id)
        return build_realtime_sample(
            transaction_id=transaction_id,
            nodes=nodes,
            edges=edges,
            label=float(edge_row.get("label", 0.0)),
            source_entity_id=str(edge_row["source_account_id"]),
            target_entity_id=str(edge_row["destination_account_id"]),
            extra_metadata=behavior,
        )

    def mark_transaction_scored(
        self,
        transaction_id: str,
        risk_score: float,
        scorer_version: str,
        behavioral_score: float,
        graph_score: float | None,
        risk_factors: list[str],
    ) -> None:
        risk_bucket = "high" if risk_score >= self.settings.risk_threshold else "normal"
        risk_factor_text = " | ".join(risk_factors)
        parameters = {
            "transaction_id": transaction_id,
            "risk_score": risk_score,
            "behavioral_score": behavioral_score,
            "graph_score": graph_score,
            "risk_bucket": risk_bucket,
            "risk_factors": risk_factor_text,
            "scored_at": datetime.now(tz=UTC).isoformat(),
            "scorer_version": scorer_version,
        }
        self.client.execute(
            """
            MATCH (tx:Transaction {id: $transaction_id})
            SET tx.risk_score = $risk_score,
                tx.behavioral_score = $behavioral_score,
                tx.graph_score = $graph_score,
                tx.risk_bucket = $risk_bucket,
                tx.risk_factors = $risk_factors,
                tx.scored_at = $scored_at,
                tx.scorer_version = $scorer_version;
            """,
            parameters,
        )
        self.client.execute(
            """
            MATCH (:Account)-[transfer:TRANSFERS_TO {transaction_id: $transaction_id}]->(:Account)
            SET transfer.risk_score = $risk_score,
                transfer.behavioral_score = $behavioral_score,
                transfer.graph_score = $graph_score,
                transfer.risk_bucket = $risk_bucket,
                transfer.risk_factors = $risk_factors,
                transfer.scored_at = $scored_at,
                transfer.scorer_version = $scorer_version;
            """,
            parameters,
        )

    def upsert_alert(
        self,
        transaction_id: str,
        risk_score: float,
        report: str,
        evidence: str | None,
        risk_factors: list[str],
    ) -> str:
        alert_id = f"alert-{transaction_id}"
        parameters = {
            "alert_id": alert_id,
            "transaction_id": transaction_id,
            "risk_score": risk_score,
            "status": "open",
            "report": report,
            "evidence": evidence,
            "risk_factors": " | ".join(risk_factors),
            "updated_at": datetime.now(tz=UTC).isoformat(),
        }
        self.client.execute(
            """
            MATCH (tx:Transaction {id: $transaction_id})
            MERGE (alert:RiskAlert {id: $alert_id})
            SET alert.risk_score = $risk_score,
                alert.status = $status,
                alert.report = $report,
                alert.evidence = $evidence,
                alert.risk_factors = $risk_factors,
                alert.updated_at = $updated_at
            MERGE (alert)-[:TARGETS]->(tx);
            """,
            parameters,
        )
        return alert_id

    def _fetch_dashboard_nodes(self) -> list[DashboardNode]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction)
                WITH tx ORDER BY tx.event_ts DESC LIMIT $transaction_limit
                OPTIONAL MATCH (tx)-[]-(neighbor)
                WITH collect(DISTINCT tx) + collect(DISTINCT neighbor) AS nodes
                UNWIND nodes AS node
                WITH DISTINCT node
                OPTIONAL MATCH (alert:RiskAlert)-[:TARGETS]->(node)
                RETURN
                    id(node) AS graph_id,
                    coalesce(node.id, node.address, toString(id(node))) AS entity_id,
                    labels(node) AS labels,
                    properties(node) AS props,
                    alert.id AS alert_id
                LIMIT $max_nodes;
                """,
                {
                    "transaction_limit": self.settings.dashboard_transaction_limit,
                    "max_nodes": self.settings.dashboard_transaction_limit * 10,
                },
            )
        )
        nodes: list[DashboardNode] = []
        for row in rows:
            labels = row.get("labels") or ["Entity"]
            props = row.get("props") or {}
            entity_type = labels[0]
            label = str(props.get("name") or props.get("id") or props.get("address") or row["entity_id"])
            nodes.append(
                DashboardNode(
                    id=str(row["entity_id"]),
                    graph_id=int(row["graph_id"]),
                    label=label,
                    entity_type=entity_type,
                    risk_score=float(props.get("risk_score", 0.0)),
                    alert_id=row.get("alert_id"),
                    details={key: self._serialize(value) for key, value in props.items()},
                )
            )
        return nodes

    def _fetch_dashboard_links(self) -> list[DashboardLink]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction)
                WITH tx ORDER BY tx.event_ts DESC LIMIT $transaction_limit
                OPTIONAL MATCH (tx)-[rel]-(neighbor)
                RETURN DISTINCT
                    id(startNode(rel)) AS source_id,
                    id(endNode(rel)) AS target_id,
                    type(rel) AS rel_type,
                    properties(rel) AS props
                LIMIT $max_links;
                """,
                {
                    "transaction_limit": self.settings.dashboard_transaction_limit,
                    "max_links": self.settings.dashboard_max_links,
                },
            )
        )
        links: list[DashboardLink] = []
        for row in rows:
            if row.get("source_id") is None or row.get("target_id") is None:
                continue
            props = row.get("props") or {}
            links.append(
                DashboardLink(
                    source=int(row["source_id"]),
                    target=int(row["target_id"]),
                    relationship=str(row["rel_type"]),
                    weight=float(props.get("amount", 1.0)),
                    risk_score=float(props.get("risk_score", 0.0)),
                )
            )
        return links

    def _fetch_alert_summaries(self) -> list[AlertSummary]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (alert:RiskAlert)-[:TARGETS]->(tx:Transaction)
                OPTIONAL MATCH (tx)-[:ORIGIN_ACCOUNT]->(src:Account)
                OPTIONAL MATCH (tx)-[:DESTINATION_ACCOUNT]->(dst:Account)
                RETURN
                    alert.id AS id,
                    tx.id AS transaction_id,
                    coalesce(tx.scenario, 'unknown') AS scenario,
                    src.id AS source_account_id,
                    dst.id AS destination_account_id,
                    alert.risk_score AS risk_score,
                    alert.status AS status,
                    alert.updated_at AS updated_at
                ORDER BY alert.updated_at DESC
                LIMIT 12;
                """
            )
        )
        return [AlertSummary(**row) for row in rows]

    def _fetch_scenario_mix(self) -> list[ScenarioSummary]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction)
                RETURN
                    coalesce(tx.scenario, 'unknown') AS scenario,
                    count(tx) AS transaction_count,
                    count(CASE WHEN coalesce(tx.risk_score, 0.0) >= $threshold THEN 1 ELSE null END) AS flagged_count
                ORDER BY transaction_count DESC
                LIMIT 8;
                """,
                {"threshold": self.settings.risk_threshold},
            )
        )
        return [ScenarioSummary(**row) for row in rows]

    def _fetch_summary(self) -> DashboardSummary:
        tx_rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction)
                RETURN
                    count(tx) AS total_transactions,
                    avg(coalesce(tx.risk_score, 0.0)) AS average_risk,
                    count(CASE WHEN coalesce(tx.risk_score, 0.0) >= $threshold THEN 1 ELSE null END) AS high_risk_transactions,
                    count(CASE WHEN coalesce(tx.is_cross_border, false) THEN 1 ELSE null END) AS cross_border_transactions,
                    sum(coalesce(tx.amount, 0.0)) AS total_exposure_usd;
                """,
                {"threshold": self.settings.risk_threshold},
            )
        )
        device_rows = list(self.client.execute_and_fetch("MATCH (d:Device) RETURN count(d) AS connected_devices;"))
        alert_rows = list(self.client.execute_and_fetch("MATCH (a:RiskAlert) RETURN count(a) AS active_alerts;"))

        total_transactions = int(tx_rows[0].get("total_transactions", 0)) if tx_rows else 0
        average_risk = float(tx_rows[0].get("average_risk", 0.0)) if tx_rows else 0.0
        high_risk_transactions = int(tx_rows[0].get("high_risk_transactions", 0)) if tx_rows else 0
        cross_border_transactions = int(tx_rows[0].get("cross_border_transactions", 0)) if tx_rows else 0
        total_exposure_usd = float(tx_rows[0].get("total_exposure_usd", 0.0)) if tx_rows else 0.0
        connected_devices = int(device_rows[0].get("connected_devices", 0)) if device_rows else 0
        active_alerts = int(alert_rows[0].get("active_alerts", 0)) if alert_rows else 0

        return DashboardSummary(
            total_transactions=total_transactions,
            active_alerts=active_alerts,
            connected_devices=connected_devices,
            average_risk=average_risk,
            high_risk_transactions=high_risk_transactions,
            cross_border_transactions=cross_border_transactions,
            total_exposure_usd=total_exposure_usd,
        )

    def _fetch_transfer_target(self, transaction_id: str) -> dict[str, Any] | None:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (src:Account)-[transfer:TRANSFERS_TO {transaction_id: $transaction_id}]->(dst:Account)
                MATCH (tx:Transaction {id: $transaction_id})
                RETURN
                    src.id AS source_account_id,
                    dst.id AS destination_account_id,
                    coalesce(transfer.synthetic_label, tx.synthetic_label, 0.0) AS label
                LIMIT 1;
                """,
                {"transaction_id": transaction_id},
            )
        )
        return rows[0] if rows else None

    def _fetch_local_nodes(self, transaction_id: str, hop_depth: int) -> list[GraphNodeRecord]:
        depth = max(1, min(hop_depth, 4))
        query = f"""
            MATCH p=(tx:Transaction {{id: $transaction_id}})-[*0..{depth}]-(node)
            UNWIND nodes(p) AS n
            RETURN DISTINCT
                id(n) AS graph_id,
                coalesce(n.id, n.address, toString(id(n))) AS entity_id,
                labels(n) AS labels,
                properties(n) AS props;
        """
        rows = list(self.client.execute_and_fetch(query, {"transaction_id": transaction_id}))
        return [
            GraphNodeRecord(
                graph_id=int(row["graph_id"]),
                entity_id=str(row["entity_id"]),
                labels=list(row.get("labels") or ["Entity"]),
                props=row.get("props") or {},
            )
            for row in rows
        ]

    def _fetch_local_edges(self, transaction_id: str, hop_depth: int) -> list[GraphEdgeRecord]:
        depth = max(1, min(hop_depth, 4))
        query = f"""
            MATCH p=(tx:Transaction {{id: $transaction_id}})-[*1..{depth}]-(node)
            UNWIND relationships(p) AS rel
            RETURN DISTINCT
                id(startNode(rel)) AS source_graph_id,
                id(endNode(rel)) AS target_graph_id,
                type(rel) AS rel_type,
                properties(rel) AS props;
        """
        rows = list(self.client.execute_and_fetch(query, {"transaction_id": transaction_id}))
        return [
            GraphEdgeRecord(
                source_graph_id=int(row["source_graph_id"]),
                target_graph_id=int(row["target_graph_id"]),
                relationship=str(row["rel_type"]),
                props=row.get("props") or {},
            )
            for row in rows
            if row.get("source_graph_id") is not None and row.get("target_graph_id") is not None
        ]

    def _fetch_behavioral_profile(self, transaction_id: str) -> dict[str, float]:
        rows = list(
            self.client.execute_and_fetch(
                """
                MATCH (tx:Transaction {id: $transaction_id})-[:ORIGIN_ACCOUNT]->(src:Account)
                MATCH (tx)-[:DESTINATION_ACCOUNT]->(dst:Account)
                OPTIONAL MATCH (src)-[hist:TRANSFERS_TO]->(:Account)
                WITH tx, src, dst, count(hist) AS source_tx_count, avg(hist.amount) AS source_avg_amount
                OPTIONAL MATCH (:Account)-[incoming:TRANSFERS_TO]->(dst)
                WITH tx, src, dst, source_tx_count, source_avg_amount, count(incoming) AS destination_inbound_count
                OPTIONAL MATCH (src)-[:BELONGS_TO]->(:User)-[:USES_DEVICE]->(device:Device)<-[:USES_DEVICE]-(:User)
                OPTIONAL MATCH (src)-[:BELONGS_TO]->(:User)-[:USES_IP]->(ip:IP)<-[:USES_IP]-(:User)
                RETURN
                    coalesce(source_tx_count, 0) AS source_tx_count,
                    coalesce(source_avg_amount, tx.amount, 1.0) AS source_avg_amount,
                    coalesce(destination_inbound_count, 0) AS destination_inbound_count,
                    count(DISTINCT device) AS shared_user_count,
                    count(DISTINCT ip) AS shared_ip_user_count,
                    coalesce(tx.source_available_balance, 0.0) AS source_available_balance,
                    coalesce(tx.amount, 0.0) AS amount;
                """,
                {"transaction_id": transaction_id},
            )
        )
        if not rows:
            return {
                "source_tx_count": 0.0,
                "amount_vs_history_ratio": 0.0,
                "destination_inbound_count": 0.0,
                "shared_user_count": 0.0,
                "shared_ip_user_count": 0.0,
                "amount_to_balance_ratio": 0.0,
            }
        row = rows[0]
        source_avg_amount = float(row.get("source_avg_amount") or 1.0)
        amount = float(row.get("amount") or 0.0)
        source_balance = float(row.get("source_available_balance") or 0.0)
        return {
            "source_tx_count": float(row.get("source_tx_count") or 0.0),
            "amount_vs_history_ratio": amount / max(source_avg_amount, 1.0),
            "destination_inbound_count": float(row.get("destination_inbound_count") or 0.0),
            "shared_user_count": float(row.get("shared_user_count") or 0.0),
            "shared_ip_user_count": float(row.get("shared_ip_user_count") or 0.0),
            "amount_to_balance_ratio": amount / max(source_balance, 1.0),
        }

    @staticmethod
    def _split_risk_factors(value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value if str(item).strip()]
        if isinstance(value, str):
            return [segment.strip() for segment in value.split("|") if segment.strip()]
        return [str(value)]

    @staticmethod
    def _serialize(value: Any) -> Any:
        try:
            json.dumps(value)
            return value
        except TypeError:
            return str(value)
