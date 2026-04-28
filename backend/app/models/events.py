from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TransactionEvent(BaseModel):
    transaction_id: str
    event_ts: datetime
    amount: float
    currency: str = "USD"
    channel: str
    payment_rail: str = "rtp"
    transaction_type: str = "p2p_transfer"
    entry_mode: str = "app"
    merchant_category: str
    merchant_id: str = "merchant-internal"
    merchant_name: str = "Internal Transfer"
    merchant_country: str = "US"
    source_user_id: str
    source_account_id: str
    source_account_type: str = "checking"
    source_bank_id: str = "bank-origin"
    source_bank_name: str = "Northstar Bank"
    source_available_balance: float = 10000.0
    destination_user_id: str
    destination_account_id: str
    destination_account_type: str = "checking"
    destination_bank_id: str = "bank-destination"
    destination_bank_name: str = "Aperture Credit"
    destination_available_balance: float = 5000.0
    device_id: str
    device_trust_score: float = 0.85
    ip_address: str
    session_id: str
    geo_country: str
    geo_city: str
    source_country: str = "US"
    destination_country: str = "US"
    kyc_level: str = "full"
    customer_segment: str = "retail"
    velocity_5m: float = 0.0
    velocity_1h: float = 0.0
    shared_device_count: int = 1
    shared_ip_count: int = 1
    account_age_hours: float = 24.0
    recipient_created_hours: float = 24.0
    chargeback_ratio_90d: float = 0.0
    login_distance_km: float = 0.0
    failed_logins_24h: int = 0
    watchlist_hit: bool = False
    sanctions_country_hit: bool = False
    is_cross_border: bool = False
    narrative: str = ""
    scenario: str = "retail_purchase"
    synthetic_label: float = 0.0


class DashboardNode(BaseModel):
    id: str
    graph_id: int
    label: str
    entity_type: str
    risk_score: float = 0.0
    alert_id: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class DashboardLink(BaseModel):
    source: int
    target: int
    relationship: str
    weight: float = 1.0
    risk_score: float = 0.0


class AlertSummary(BaseModel):
    id: str
    transaction_id: str
    scenario: str = "unknown"
    source_account_id: str | None = None
    destination_account_id: str | None = None
    risk_score: float
    status: str
    updated_at: str | None = None


class ScenarioSummary(BaseModel):
    scenario: str
    transaction_count: int
    flagged_count: int


class TransactionFeedItem(BaseModel):
    transaction_id: str
    event_ts: str
    amount: float
    currency: str
    source_account_id: str
    destination_account_id: str
    source_bank_name: str | None = None
    destination_bank_name: str | None = None
    merchant_name: str | None = None
    merchant_category: str
    channel: str
    payment_rail: str
    scenario: str
    risk_score: float = 0.0
    risk_bucket: str = "normal"
    status: str = "clear"
    is_cross_border: bool = False
    alert_id: str | None = None


class DashboardSummary(BaseModel):
    total_transactions: int
    active_alerts: int
    connected_devices: int
    average_risk: float
    high_risk_transactions: int
    cross_border_transactions: int
    total_exposure_usd: float


class DashboardResponse(BaseModel):
    summary: DashboardSummary
    nodes: list[DashboardNode]
    links: list[DashboardLink]
    alerts: list[AlertSummary]
    transactions: list[TransactionFeedItem]
    scenario_mix: list[ScenarioSummary]
    updated_at: str


class InvestigationResponse(BaseModel):
    alert_id: str
    transaction_id: str
    risk_score: float
    status: str
    report: str
    evidence: str | None = None
    risk_factors: list[str] = Field(default_factory=list)
    transaction_details: dict[str, Any] = Field(default_factory=dict)
    related_entities: list[dict[str, Any]] = Field(default_factory=list)
    updated_at: str | None = None


class HealthResponse(BaseModel):
    status: str
    memgraph: str
