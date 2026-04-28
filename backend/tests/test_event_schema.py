from datetime import UTC, datetime

from app.models.events import TransactionEvent


def test_transaction_event_requires_core_fields() -> None:
    event = TransactionEvent(
        transaction_id="txn-1",
        event_ts=datetime.now(tz=UTC),
        amount=100.5,
        channel="wire",
        merchant_category="gaming",
        source_user_id="user-1",
        source_account_id="acct-1",
        destination_user_id="user-2",
        destination_account_id="acct-2",
        device_id="device-1",
        ip_address="203.0.113.10",
        session_id="session-1",
        geo_country="US",
        geo_city="Austin",
    )

    assert event.currency == "USD"
    assert event.synthetic_label == 0.0
