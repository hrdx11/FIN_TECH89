from __future__ import annotations

import json
from typing import Any

import mgp


UPSERT_TRANSACTION = """
MERGE (source_user:User {id: $source_user_id})
SET source_user.last_seen = $event_ts,
    source_user.kyc_level = $kyc_level,
    source_user.customer_segment = $customer_segment,
    source_user.watchlist_hit = $watchlist_hit

MERGE (destination_user:User {id: $destination_user_id})
SET destination_user.last_seen = $event_ts

MERGE (source_bank:Bank {id: $source_bank_id})
SET source_bank.name = $source_bank_name,
    source_bank.country = $source_country

MERGE (destination_bank:Bank {id: $destination_bank_id})
SET destination_bank.name = $destination_bank_name,
    destination_bank.country = $destination_country

MERGE (source_account:Account {id: $source_account_id})
SET source_account.account_type = $source_account_type,
    source_account.account_age_hours = $account_age_hours,
    source_account.available_balance = $source_available_balance,
    source_account.last_seen = $event_ts

MERGE (destination_account:Account {id: $destination_account_id})
SET destination_account.account_type = $destination_account_type,
    destination_account.available_balance = $destination_available_balance,
    destination_account.recipient_created_hours = $recipient_created_hours,
    destination_account.last_seen = $event_ts

MERGE (source_account)-[:BELONGS_TO]->(source_user)
MERGE (destination_account)-[:BELONGS_TO]->(destination_user)
MERGE (source_account)-[:HELD_AT]->(source_bank)
MERGE (destination_account)-[:HELD_AT]->(destination_bank)

MERGE (device:Device {id: $device_id})
SET device.shared_device_count = $shared_device_count,
    device.device_trust_score = $device_trust_score,
    device.last_seen = $event_ts

MERGE (ip:IP {address: $ip_address})
SET ip.shared_ip_count = $shared_ip_count,
    ip.last_seen = $event_ts

MERGE (merchant:Merchant {id: $merchant_id})
SET merchant.name = $merchant_name,
    merchant.category = $merchant_category,
    merchant.country = $merchant_country

MERGE (transaction:Transaction {id: $transaction_id})
SET transaction.amount = $amount,
    transaction.currency = $currency,
    transaction.channel = $channel,
    transaction.payment_rail = $payment_rail,
    transaction.transaction_type = $transaction_type,
    transaction.entry_mode = $entry_mode,
    transaction.merchant_category = $merchant_category,
    transaction.merchant_name = $merchant_name,
    transaction.event_ts = $event_ts,
    transaction.geo_country = $geo_country,
    transaction.geo_city = $geo_city,
    transaction.session_id = $session_id,
    transaction.velocity_5m = $velocity_5m,
    transaction.velocity_1h = $velocity_1h,
    transaction.account_age_hours = $account_age_hours,
    transaction.recipient_created_hours = $recipient_created_hours,
    transaction.chargeback_ratio_90d = $chargeback_ratio_90d,
    transaction.login_distance_km = $login_distance_km,
    transaction.failed_logins_24h = $failed_logins_24h,
    transaction.device_trust_score = $device_trust_score,
    transaction.source_available_balance = $source_available_balance,
    transaction.destination_available_balance = $destination_available_balance,
    transaction.source_country = $source_country,
    transaction.destination_country = $destination_country,
    transaction.watchlist_hit = $watchlist_hit,
    transaction.sanctions_country_hit = $sanctions_country_hit,
    transaction.is_cross_border = $is_cross_border,
    transaction.narrative = $narrative,
    transaction.scenario = $scenario,
    transaction.synthetic_label = $synthetic_label

MERGE (source_user)-[:USES_DEVICE]->(device)
MERGE (source_user)-[:USES_IP]->(ip)
MERGE (transaction)-[:ORIGIN_ACCOUNT]->(source_account)
MERGE (transaction)-[:DESTINATION_ACCOUNT]->(destination_account)
MERGE (transaction)-[:INITIATED]->(source_user)
MERGE (transaction)-[:BENEFITS]->(destination_user)
MERGE (transaction)-[:OBSERVED_FROM]->(ip)
MERGE (transaction)-[:SETTLES_VIA]->(merchant)

MERGE (source_account)-[transfer:TRANSFERS_TO {transaction_id: $transaction_id}]->(destination_account)
SET transfer.amount = $amount,
    transfer.currency = $currency,
    transfer.channel = $channel,
    transfer.payment_rail = $payment_rail,
    transfer.transaction_type = $transaction_type,
    transfer.event_ts = $event_ts,
    transfer.velocity_5m = $velocity_5m,
    transfer.velocity_1h = $velocity_1h,
    transfer.shared_device_count = $shared_device_count,
    transfer.shared_ip_count = $shared_ip_count,
    transfer.device_trust_score = $device_trust_score,
    transfer.chargeback_ratio_90d = $chargeback_ratio_90d,
    transfer.login_distance_km = $login_distance_km,
    transfer.failed_logins_24h = $failed_logins_24h,
    transfer.recipient_created_hours = $recipient_created_hours,
    transfer.source_available_balance = $source_available_balance,
    transfer.destination_available_balance = $destination_available_balance,
    transfer.is_cross_border = $is_cross_border,
    transfer.watchlist_hit = $watchlist_hit,
    transfer.sanctions_country_hit = $sanctions_country_hit,
    transfer.scenario = $scenario,
    transfer.synthetic_label = $synthetic_label
"""


def _normalize_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "transaction_id": str(payload["transaction_id"]),
        "event_ts": str(payload["event_ts"]),
        "amount": float(payload["amount"]),
        "currency": str(payload.get("currency", "USD")),
        "channel": str(payload["channel"]),
        "payment_rail": str(payload.get("payment_rail", "rtp")),
        "transaction_type": str(payload.get("transaction_type", "p2p_transfer")),
        "entry_mode": str(payload.get("entry_mode", "app")),
        "merchant_category": str(payload["merchant_category"]),
        "merchant_id": str(payload.get("merchant_id", "merchant-internal")),
        "merchant_name": str(payload.get("merchant_name", "Internal Transfer")),
        "merchant_country": str(payload.get("merchant_country", "US")),
        "source_user_id": str(payload["source_user_id"]),
        "source_account_id": str(payload["source_account_id"]),
        "source_account_type": str(payload.get("source_account_type", "checking")),
        "source_bank_id": str(payload.get("source_bank_id", "bank-origin")),
        "source_bank_name": str(payload.get("source_bank_name", "Northstar Bank")),
        "source_available_balance": float(payload.get("source_available_balance", 0.0)),
        "destination_user_id": str(payload["destination_user_id"]),
        "destination_account_id": str(payload["destination_account_id"]),
        "destination_account_type": str(payload.get("destination_account_type", "checking")),
        "destination_bank_id": str(payload.get("destination_bank_id", "bank-destination")),
        "destination_bank_name": str(payload.get("destination_bank_name", "Aperture Credit")),
        "destination_available_balance": float(payload.get("destination_available_balance", 0.0)),
        "device_id": str(payload["device_id"]),
        "device_trust_score": float(payload.get("device_trust_score", 0.85)),
        "ip_address": str(payload["ip_address"]),
        "session_id": str(payload["session_id"]),
        "geo_country": str(payload["geo_country"]),
        "geo_city": str(payload["geo_city"]),
        "source_country": str(payload.get("source_country", "US")),
        "destination_country": str(payload.get("destination_country", "US")),
        "kyc_level": str(payload.get("kyc_level", "full")),
        "customer_segment": str(payload.get("customer_segment", "retail")),
        "velocity_5m": float(payload.get("velocity_5m", 0.0)),
        "velocity_1h": float(payload.get("velocity_1h", 0.0)),
        "shared_device_count": int(payload.get("shared_device_count", 1)),
        "shared_ip_count": int(payload.get("shared_ip_count", 1)),
        "account_age_hours": float(payload.get("account_age_hours", 24.0)),
        "recipient_created_hours": float(payload.get("recipient_created_hours", 24.0)),
        "chargeback_ratio_90d": float(payload.get("chargeback_ratio_90d", 0.0)),
        "login_distance_km": float(payload.get("login_distance_km", 0.0)),
        "failed_logins_24h": int(payload.get("failed_logins_24h", 0)),
        "watchlist_hit": bool(payload.get("watchlist_hit", False)),
        "sanctions_country_hit": bool(payload.get("sanctions_country_hit", False)),
        "is_cross_border": bool(payload.get("is_cross_border", False)),
        "narrative": str(payload.get("narrative", "")),
        "scenario": str(payload.get("scenario", "retail_purchase")),
        "synthetic_label": float(payload.get("synthetic_label", 0.0)),
    }


@mgp.transformation
def ingest_transaction(messages: mgp.Messages) -> mgp.Record(query=str, parameters=mgp.Nullable[mgp.Map]):
    records = []
    for index in range(messages.total_messages()):
        payload = json.loads(messages.message_at(index).payload().decode("utf-8"))
        records.append(
            mgp.Record(
                query=UPSERT_TRANSACTION,
                parameters=_normalize_payload(payload),
            )
        )
    return records
