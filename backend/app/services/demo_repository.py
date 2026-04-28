from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime
from typing import Any

from app.core.config import Settings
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


class DemoRepository:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._seed()

    def _seed(self) -> None:
        now = datetime.now(tz=UTC).isoformat()
        self.nodes = [
            DashboardNode(
                id="txn-00000017",
                graph_id=17,
                label="txn-00000017",
                entity_type="Transaction",
                risk_score=0.94,
                alert_id="alert-txn-00000017",
                details={
                    "amount": 18450.33,
                    "channel": "instant_pay",
                    "payment_rail": "rtp",
                    "scenario": "mule_ring_layering",
                    "geo_city": "Dubai",
                    "merchant_name": "ChainBlocks",
                },
            ),
            DashboardNode(
                id="acct-mule-a",
                graph_id=101,
                label="acct-mule-a",
                entity_type="Account",
                risk_score=0.88,
                details={"account_age_hours": 8.5, "available_balance": 9450.44},
            ),
            DashboardNode(
                id="acct-mule-b",
                graph_id=102,
                label="acct-mule-b",
                entity_type="Account",
                risk_score=0.84,
                details={"account_age_hours": 11.2, "recipient_created_hours": 5.1},
            ),
            DashboardNode(
                id="device-ring-01",
                graph_id=203,
                label="device-ring-01",
                entity_type="Device",
                risk_score=0.21,
                details={"shared_device_count": 5, "device_trust_score": 0.12},
            ),
            DashboardNode(
                id="198.51.100.14",
                graph_id=204,
                label="198.51.100.14",
                entity_type="IP",
                risk_score=0.18,
                details={"shared_ip_count": 4},
            ),
            DashboardNode(
                id="bank-desert",
                graph_id=410,
                label="Desert Capital",
                entity_type="Bank",
                risk_score=0.02,
                details={"country": "AE"},
            ),
            DashboardNode(
                id="txn-00000037",
                graph_id=37,
                label="txn-00000037",
                entity_type="Transaction",
                risk_score=0.97,
                alert_id="alert-txn-00000037",
                details={
                    "amount": 12600.18,
                    "channel": "mobile_app",
                    "payment_rail": "rtp",
                    "scenario": "account_takeover_cashout",
                    "geo_city": "Dubai",
                    "merchant_name": "Cashout Transfer",
                },
            ),
        ]
        self.links = [
            DashboardLink(source=17, target=101, relationship="ORIGIN_ACCOUNT", weight=18450, risk_score=0.94),
            DashboardLink(source=17, target=102, relationship="DESTINATION_ACCOUNT", weight=18450, risk_score=0.94),
            DashboardLink(source=101, target=102, relationship="TRANSFERS_TO", weight=18450, risk_score=0.94),
            DashboardLink(source=101, target=203, relationship="USES_DEVICE", weight=1, risk_score=0.70),
            DashboardLink(source=101, target=204, relationship="USES_IP", weight=1, risk_score=0.72),
            DashboardLink(source=102, target=410, relationship="HELD_AT", weight=1, risk_score=0.10),
            DashboardLink(source=37, target=410, relationship="DESTINATION_BANK", weight=12600, risk_score=0.97),
        ]
        self.transactions = [
            TransactionFeedItem(
                transaction_id="txn-00000017",
                event_ts=now,
                amount=18450.33,
                currency="USD",
                source_account_id="acct-mule-a",
                destination_account_id="acct-mule-b",
                source_bank_name="Northstar Bank",
                destination_bank_name="Desert Capital",
                merchant_name="ChainBlocks",
                merchant_category="crypto",
                channel="instant_pay",
                payment_rail="rtp",
                scenario="mule_ring_layering",
                risk_score=0.94,
                risk_bucket="high",
                status="under_review",
                is_cross_border=True,
                alert_id="alert-txn-00000017",
            ),
            TransactionFeedItem(
                transaction_id="txn-00000037",
                event_ts=now,
                amount=12600.18,
                currency="USD",
                source_account_id="acct-user-0077",
                destination_account_id="acct-cashout-001",
                source_bank_name="Aperture Credit",
                destination_bank_name="Desert Capital",
                merchant_name="Cashout Transfer",
                merchant_category="p2p_cashout",
                channel="mobile_app",
                payment_rail="rtp",
                scenario="account_takeover_cashout",
                risk_score=0.97,
                risk_bucket="high",
                status="under_review",
                is_cross_border=True,
                alert_id="alert-txn-00000037",
            ),
            TransactionFeedItem(
                transaction_id="txn-00000023",
                event_ts=now,
                amount=9940.12,
                currency="USD",
                source_account_id="acct-0123",
                destination_account_id="acct-smurf-011",
                source_bank_name="Orbit Commercial",
                destination_bank_name="Desert Capital",
                merchant_name="External Beneficiary",
                merchant_category="consulting",
                channel="wire",
                payment_rail="swift",
                scenario="structuring_smurfing",
                risk_score=0.81,
                risk_bucket="elevated",
                status="clear",
                is_cross_border=True,
            ),
            TransactionFeedItem(
                transaction_id="txn-00000011",
                event_ts=now,
                amount=2450.22,
                currency="USD",
                source_account_id="acct-0049",
                destination_account_id="acct-foreign-0088",
                source_bank_name="Northstar Bank",
                destination_bank_name="Meridian Finance",
                merchant_name="Cross Border Transfer",
                merchant_category="family_support",
                channel="mobile_app",
                payment_rail="swift",
                scenario="cross_border_remittance",
                risk_score=0.34,
                risk_bucket="normal",
                status="clear",
                is_cross_border=True,
            ),
        ]
        self.scenario_mix = [
            ScenarioSummary(scenario="retail_purchase", transaction_count=3612, flagged_count=0),
            ScenarioSummary(scenario="cross_border_remittance", transaction_count=422, flagged_count=3),
            ScenarioSummary(scenario="salary_credit", transaction_count=314, flagged_count=0),
            ScenarioSummary(scenario="mule_ring_layering", transaction_count=18, flagged_count=18),
            ScenarioSummary(scenario="account_takeover_cashout", transaction_count=9, flagged_count=9),
            ScenarioSummary(scenario="structuring_smurfing", transaction_count=13, flagged_count=7),
        ]
        self.alerts: dict[str, InvestigationResponse] = {
            "alert-txn-00000017": InvestigationResponse(
                alert_id="alert-txn-00000017",
                transaction_id="txn-00000017",
                risk_score=0.94,
                status="open",
                report=(
                    "The transaction sits inside a tight two-hop ring of recently created accounts that reuse the "
                    "same device and IP infrastructure. Funds move rapidly from one mule account to another with "
                    "unusually high velocity and no established payment history, which is consistent with layering behavior before cash-out."
                ),
                evidence='{"shared_artifacts":["device-ring-01","198.51.100.14"]}',
                risk_factors=[
                    "transaction velocity exceeds the normal behavioral envelope",
                    "shared infrastructure links the transaction to other accounts",
                    "beneficiary account is newly created",
                    "cross-border movement increases money-laundering exposure",
                ],
                transaction_details={
                    "amount": 18450.33,
                    "payment_rail": "rtp",
                    "scenario": "mule_ring_layering",
                    "source_account_id": "acct-mule-a",
                    "destination_account_id": "acct-mule-b",
                },
                related_entities=[
                    {"id": "acct-mule-a", "labels": ["Account"], "props": {"account_age_hours": 8.5}},
                    {"id": "acct-mule-b", "labels": ["Account"], "props": {"account_age_hours": 11.2}},
                    {"id": "device-ring-01", "labels": ["Device"], "props": {"shared_device_count": 5}},
                ],
                updated_at=now,
            ),
            "alert-txn-00000037": InvestigationResponse(
                alert_id="alert-txn-00000037",
                transaction_id="txn-00000037",
                risk_score=0.97,
                status="open",
                report=(
                    "This transfer resembles an account takeover cash-out. The source account belongs to an established "
                    "customer, but the session pivots to a low-trust device, impossible-travel geography, multiple failed "
                    "logins, and a newly created beneficiary account that immediately receives high-value outbound funds."
                ),
                evidence='{"signals":["failed_logins","device_trust","remote_geo"]}',
                risk_factors=[
                    "device trust score is materially degraded",
                    "login geography indicates impossible travel or remote takeover",
                    "multiple failed logins preceded the transfer",
                    "transfer size consumes an unusually high share of available balance",
                ],
                transaction_details={
                    "amount": 12600.18,
                    "payment_rail": "rtp",
                    "scenario": "account_takeover_cashout",
                    "source_account_id": "acct-user-0077",
                    "destination_account_id": "acct-cashout-001",
                },
                related_entities=[
                    {"id": "acct-user-0077", "labels": ["Account"], "props": {"account_age_hours": 7200}},
                    {"id": "device-ato-09", "labels": ["Device"], "props": {"device_trust_score": 0.09}},
                    {"id": "198.51.100.88", "labels": ["IP"], "props": {"shared_ip_count": 5}},
                ],
                updated_at=now,
            ),
        }

    def healthcheck(self) -> str:
        return "demo"

    def fetch_dashboard(self) -> DashboardResponse:
        return DashboardResponse(
            summary=self._summary(),
            nodes=deepcopy(self.nodes),
            links=deepcopy(self.links),
            alerts=self._alert_summaries(),
            transactions=deepcopy(self.transactions),
            scenario_mix=deepcopy(self.scenario_mix),
            updated_at=datetime.now(tz=UTC).isoformat(),
        )

    def fetch_recent_transactions(self, limit: int = 24) -> list[TransactionFeedItem]:
        return deepcopy(self.transactions[:limit])

    def fetch_alert(self, alert_id: str) -> InvestigationResponse | None:
        alert = self.alerts.get(alert_id)
        return deepcopy(alert) if alert else None

    def fetch_pending_transactions(self, limit: int = 12) -> list[str]:
        return []

    def fetch_transaction_score(self, transaction_id: str) -> float | None:
        transaction = self._find_transaction(transaction_id)
        return transaction.risk_score if transaction else None

    def fetch_transaction_risk_factors(self, transaction_id: str) -> list[str]:
        alert = self.alerts.get(f"alert-{transaction_id}")
        if alert:
            return list(alert.risk_factors)
        transaction = self._find_transaction(transaction_id)
        if transaction is None:
            return []
        if transaction.scenario == "structuring_smurfing":
            return [
                "amount deviates sharply from the source account baseline",
                "cross-border movement increases money-laundering exposure",
            ]
        if transaction.scenario == "cross_border_remittance":
            return ["cross-border movement increases money-laundering exposure"]
        return ["graph and behavior signals jointly exceed the alerting threshold"]

    def fetch_realtime_sample(self, transaction_id: str, hop_depth: int):
        return None

    def mark_transaction_scored(
        self,
        transaction_id: str,
        risk_score: float,
        scorer_version: str,
        behavioral_score: float,
        graph_score: float | None,
        risk_factors: list[str],
    ) -> None:
        return None

    def upsert_alert(
        self,
        transaction_id: str,
        risk_score: float,
        report: str,
        evidence: str | None,
        risk_factors: list[str],
    ) -> str:
        alert_id = f"alert-{transaction_id}"
        transaction = self._find_transaction(transaction_id)
        now = datetime.now(tz=UTC).isoformat()
        if transaction is not None:
            transaction.alert_id = alert_id
            transaction.status = "under_review"
            transaction.risk_bucket = "high" if risk_score >= self.settings.risk_threshold else "elevated"
        self.alerts[alert_id] = InvestigationResponse(
            alert_id=alert_id,
            transaction_id=transaction_id,
            risk_score=risk_score,
            status="open",
            report=report,
            evidence=evidence,
            risk_factors=list(risk_factors),
            transaction_details={
                "amount": transaction.amount if transaction else 0.0,
                "payment_rail": transaction.payment_rail if transaction else "unknown",
                "scenario": transaction.scenario if transaction else "manual_review",
                "source_account_id": transaction.source_account_id if transaction else "unknown",
                "destination_account_id": transaction.destination_account_id if transaction else "unknown",
            },
            related_entities=[],
            updated_at=now,
        )
        self._set_node_alert(transaction_id, alert_id, risk_score)
        return alert_id

    def _summary(self) -> DashboardSummary:
        high_risk_transactions = sum(1 for transaction in self.transactions if transaction.risk_score >= self.settings.risk_threshold)
        cross_border_transactions = sum(1 for transaction in self.transactions if transaction.is_cross_border)
        total_exposure_usd = sum(transaction.amount for transaction in self.transactions)
        average_risk = sum(transaction.risk_score for transaction in self.transactions) / max(len(self.transactions), 1)
        return DashboardSummary(
            total_transactions=4821,
            active_alerts=len(self.alerts),
            connected_devices=164,
            average_risk=average_risk,
            high_risk_transactions=high_risk_transactions,
            cross_border_transactions=cross_border_transactions,
            total_exposure_usd=total_exposure_usd,
        )

    def _alert_summaries(self) -> list[AlertSummary]:
        summaries: list[AlertSummary] = []
        for alert_id, alert in sorted(self.alerts.items(), key=lambda item: item[1].updated_at or "", reverse=True):
            transaction = self._find_transaction(alert.transaction_id)
            summaries.append(
                AlertSummary(
                    id=alert_id,
                    transaction_id=alert.transaction_id,
                    scenario=(transaction.scenario if transaction else "unknown"),
                    source_account_id=(transaction.source_account_id if transaction else None),
                    destination_account_id=(transaction.destination_account_id if transaction else None),
                    risk_score=alert.risk_score,
                    status=alert.status,
                    updated_at=alert.updated_at,
                )
            )
        return summaries

    def _find_transaction(self, transaction_id: str) -> TransactionFeedItem | None:
        for transaction in self.transactions:
            if transaction.transaction_id == transaction_id:
                return transaction
        return None

    def _set_node_alert(self, transaction_id: str, alert_id: str, risk_score: float) -> None:
        for node in self.nodes:
            if node.id == transaction_id:
                node.alert_id = alert_id
                node.risk_score = risk_score
                return
