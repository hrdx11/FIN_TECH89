from __future__ import annotations

import argparse
import asyncio
import json
import random
from datetime import UTC, datetime

from aiokafka import AIOKafkaProducer

from app.core.config import get_settings
from app.models.events import TransactionEvent


BANKS = [
    ("bank-northstar", "Northstar Bank", "US"),
    ("bank-aperture", "Aperture Credit", "US"),
    ("bank-orbit", "Orbit Commercial", "GB"),
    ("bank-meridian", "Meridian Finance", "SG"),
    ("bank-desert", "Desert Capital", "AE"),
]

MERCHANTS = [
    ("merch-apple", "Apple Store", "electronics", "US"),
    ("merch-air", "SkyJet Travel", "travel", "GB"),
    ("merch-fresh", "FreshBasket", "grocery", "US"),
    ("merch-lux", "LuxMarket", "marketplace", "SG"),
    ("merch-chain", "ChainBlocks", "crypto", "AE"),
]

CITIES = [
    ("US", "New York"),
    ("US", "Austin"),
    ("GB", "London"),
    ("SG", "Singapore"),
    ("AE", "Dubai"),
]

PAYMENT_RAILS = ["ach", "rtp", "swift", "card", "wallet"]
CHANNELS = ["card_present", "card_not_present", "wire", "instant_pay", "wallet", "mobile_app"]
ENTRY_MODES = ["app", "web", "card_swipe", "card_chip", "api"]
ACCOUNT_TYPES = ["checking", "savings", "business"]
SEGMENTS = ["retail", "affluent", "smb", "enterprise"]


class FraudEventFactory:
    def __init__(self) -> None:
        random.seed(7)
        self.normal_user_count = 240
        self.mule_ring = ["mule-a", "mule-b", "mule-c", "mule-d", "mule-e"]
        self.ato_victims = ["user-0077", "user-0134", "user-0188"]
        self.shared_devices = ["device-ring-01", "device-ring-02", "device-ato-09"]
        self.shared_ips = ["198.51.100.14", "198.51.100.27", "198.51.100.88"]

    def build(self, index: int) -> TransactionEvent:
        if index % 37 == 0:
            return self._account_takeover_event(index)
        if index % 19 == 0 or index % 29 == 0:
            return self._fraud_ring_event(index)
        if index % 23 == 0:
            return self._smurfing_event(index)
        if index % 11 == 0:
            return self._remittance_event(index)
        if index % 7 == 0:
            return self._salary_event(index)
        return self._retail_event(index)

    def _retail_event(self, index: int) -> TransactionEvent:
        src_idx = random.randint(1, self.normal_user_count)
        dst_idx = random.randint(1, self.normal_user_count)
        merchant_id, merchant_name, category, merchant_country = random.choice(MERCHANTS)
        source_bank_id, source_bank_name, source_country = random.choice(BANKS[:3])
        destination_bank_id, destination_bank_name, destination_country = random.choice(BANKS[:3])
        geo_country, geo_city = random.choice(CITIES[:3])
        amount = round(random.uniform(12, 2800), 2)
        return TransactionEvent(
            transaction_id=f"txn-{index:08d}",
            event_ts=datetime.now(tz=UTC),
            amount=amount,
            channel=random.choice(CHANNELS),
            payment_rail=random.choice(["card", "wallet", "ach"]),
            transaction_type="retail_purchase",
            entry_mode=random.choice(ENTRY_MODES),
            merchant_category=category,
            merchant_id=merchant_id,
            merchant_name=merchant_name,
            merchant_country=merchant_country,
            source_user_id=f"user-{src_idx:04d}",
            source_account_id=f"acct-{src_idx:04d}",
            source_account_type=random.choice(ACCOUNT_TYPES[:2]),
            source_bank_id=source_bank_id,
            source_bank_name=source_bank_name,
            source_available_balance=round(random.uniform(2500, 95000), 2),
            destination_user_id=f"merchant-user-{dst_idx:04d}",
            destination_account_id=f"acct-merchant-{dst_idx:04d}",
            destination_account_type="business",
            destination_bank_id=destination_bank_id,
            destination_bank_name=destination_bank_name,
            destination_available_balance=round(random.uniform(5000, 150000), 2),
            device_id=f"device-{random.randint(1, 420):04d}",
            device_trust_score=round(random.uniform(0.72, 0.98), 3),
            ip_address=f"203.0.113.{random.randint(10, 220)}",
            session_id=f"session-{index:08d}",
            geo_country=geo_country,
            geo_city=geo_city,
            source_country=source_country,
            destination_country=destination_country,
            kyc_level="full",
            customer_segment=random.choice(SEGMENTS),
            velocity_5m=round(random.uniform(0.0, 2.2), 3),
            velocity_1h=round(random.uniform(1.0, 7.0), 3),
            shared_device_count=1,
            shared_ip_count=1,
            account_age_hours=round(random.uniform(300, 18000), 2),
            recipient_created_hours=round(random.uniform(800, 14000), 2),
            chargeback_ratio_90d=round(random.uniform(0.0, 0.03), 3),
            login_distance_km=round(random.uniform(0, 45), 2),
            failed_logins_24h=random.randint(0, 1),
            narrative="Consumer purchase cleared through standard authorization controls.",
            scenario="retail_purchase",
            synthetic_label=0.0,
        )

    def _salary_event(self, index: int) -> TransactionEvent:
        employee_idx = random.randint(1, self.normal_user_count)
        source_bank_id, source_bank_name, source_country = BANKS[0]
        destination_bank_id, destination_bank_name, destination_country = random.choice(BANKS[:2])
        amount = round(random.uniform(1800, 8400), 2)
        return TransactionEvent(
            transaction_id=f"txn-{index:08d}",
            event_ts=datetime.now(tz=UTC),
            amount=amount,
            channel="api",
            payment_rail="ach",
            transaction_type="salary_credit",
            entry_mode="api",
            merchant_category="payroll",
            merchant_id="merch-payroll",
            merchant_name="Northstar Payroll",
            merchant_country="US",
            source_user_id="corp-payroll",
            source_account_id="acct-payroll-master",
            source_account_type="business",
            source_bank_id=source_bank_id,
            source_bank_name=source_bank_name,
            source_available_balance=650000.0,
            destination_user_id=f"user-{employee_idx:04d}",
            destination_account_id=f"acct-{employee_idx:04d}",
            destination_account_type="checking",
            destination_bank_id=destination_bank_id,
            destination_bank_name=destination_bank_name,
            destination_available_balance=round(random.uniform(1200, 25000), 2),
            device_id="device-payroll-batch",
            device_trust_score=0.99,
            ip_address="203.0.113.8",
            session_id=f"payroll-session-{index:08d}",
            geo_country="US",
            geo_city="Austin",
            source_country=source_country,
            destination_country=destination_country,
            customer_segment="enterprise",
            velocity_5m=0.4,
            velocity_1h=1.6,
            shared_device_count=1,
            shared_ip_count=1,
            account_age_hours=15000.0,
            recipient_created_hours=6000.0,
            chargeback_ratio_90d=0.0,
            login_distance_km=0.0,
            failed_logins_24h=0,
            narrative="Scheduled payroll credit to a known employee account.",
            scenario="salary_credit",
            synthetic_label=0.0,
        )

    def _remittance_event(self, index: int) -> TransactionEvent:
        src_idx = random.randint(1, self.normal_user_count)
        dst_idx = random.randint(1, self.normal_user_count)
        source_bank_id, source_bank_name, source_country = BANKS[0]
        destination_bank_id, destination_bank_name, destination_country = random.choice(BANKS[2:])
        geo_country, geo_city = random.choice(CITIES[2:])
        amount = round(random.uniform(950, 6900), 2)
        return TransactionEvent(
            transaction_id=f"txn-{index:08d}",
            event_ts=datetime.now(tz=UTC),
            amount=amount,
            channel="mobile_app",
            payment_rail="swift",
            transaction_type="remittance",
            entry_mode="app",
            merchant_category="family_support",
            merchant_id="merchant-internal",
            merchant_name="Cross Border Transfer",
            merchant_country=destination_country,
            source_user_id=f"user-{src_idx:04d}",
            source_account_id=f"acct-{src_idx:04d}",
            source_account_type="checking",
            source_bank_id=source_bank_id,
            source_bank_name=source_bank_name,
            source_available_balance=round(random.uniform(2800, 42000), 2),
            destination_user_id=f"user-foreign-{dst_idx:04d}",
            destination_account_id=f"acct-foreign-{dst_idx:04d}",
            destination_account_type="checking",
            destination_bank_id=destination_bank_id,
            destination_bank_name=destination_bank_name,
            destination_available_balance=round(random.uniform(400, 9000), 2),
            device_id=f"device-{random.randint(1, 420):04d}",
            device_trust_score=round(random.uniform(0.68, 0.96), 3),
            ip_address=f"203.0.113.{random.randint(20, 220)}",
            session_id=f"remit-session-{index:08d}",
            geo_country=geo_country,
            geo_city=geo_city,
            source_country=source_country,
            destination_country=destination_country,
            customer_segment="retail",
            velocity_5m=round(random.uniform(0.7, 3.8), 3),
            velocity_1h=round(random.uniform(2.0, 11.0), 3),
            shared_device_count=1,
            shared_ip_count=1,
            account_age_hours=round(random.uniform(500, 12000), 2),
            recipient_created_hours=round(random.uniform(50, 2400), 2),
            chargeback_ratio_90d=round(random.uniform(0.0, 0.02), 3),
            login_distance_km=round(random.uniform(5, 450), 2),
            failed_logins_24h=random.randint(0, 1),
            is_cross_border=True,
            narrative="Legitimate cross-border transfer candidate with routine remittance characteristics.",
            scenario="cross_border_remittance",
            synthetic_label=0.0,
        )

    def _fraud_ring_event(self, index: int) -> TransactionEvent:
        src = random.choice(self.mule_ring)
        dst = random.choice([user for user in self.mule_ring if user != src])
        source_bank_id, source_bank_name, source_country = BANKS[0]
        destination_bank_id, destination_bank_name, destination_country = BANKS[4]
        amount = round(random.uniform(8500, 52000), 2)
        return TransactionEvent(
            transaction_id=f"txn-{index:08d}",
            event_ts=datetime.now(tz=UTC),
            amount=amount,
            channel="instant_pay",
            payment_rail="rtp",
            transaction_type="p2p_transfer",
            entry_mode="app",
            merchant_category="crypto",
            merchant_id="merch-chain",
            merchant_name="ChainBlocks",
            merchant_country="AE",
            source_user_id=src,
            source_account_id=f"acct-{src}",
            source_account_type="checking",
            source_bank_id=source_bank_id,
            source_bank_name=source_bank_name,
            source_available_balance=round(random.uniform(9000, 12000), 2),
            destination_user_id=dst,
            destination_account_id=f"acct-{dst}",
            destination_account_type="checking",
            destination_bank_id=destination_bank_id,
            destination_bank_name=destination_bank_name,
            destination_available_balance=round(random.uniform(400, 1800), 2),
            device_id=random.choice(self.shared_devices[:2]),
            device_trust_score=round(random.uniform(0.06, 0.26), 3),
            ip_address=random.choice(self.shared_ips[:2]),
            session_id=f"ring-session-{index:08d}",
            geo_country="AE",
            geo_city="Dubai",
            source_country=source_country,
            destination_country=destination_country,
            kyc_level="lite",
            customer_segment="retail",
            velocity_5m=round(random.uniform(5.5, 19.0), 3),
            velocity_1h=round(random.uniform(12.0, 34.0), 3),
            shared_device_count=random.randint(3, 8),
            shared_ip_count=random.randint(3, 7),
            account_age_hours=round(random.uniform(2, 72), 2),
            recipient_created_hours=round(random.uniform(1, 24), 2),
            chargeback_ratio_90d=round(random.uniform(0.08, 0.24), 3),
            login_distance_km=round(random.uniform(1800, 8200), 2),
            failed_logins_24h=random.randint(3, 9),
            sanctions_country_hit=True,
            is_cross_border=True,
            narrative="Layering-style movement across mule accounts with shared infrastructure and rapid cross-border hops.",
            scenario="mule_ring_layering",
            synthetic_label=1.0,
        )

    def _account_takeover_event(self, index: int) -> TransactionEvent:
        victim = random.choice(self.ato_victims)
        source_bank_id, source_bank_name, source_country = BANKS[1]
        destination_bank_id, destination_bank_name, destination_country = BANKS[4]
        amount = round(random.uniform(3200, 26000), 2)
        return TransactionEvent(
            transaction_id=f"txn-{index:08d}",
            event_ts=datetime.now(tz=UTC),
            amount=amount,
            channel="mobile_app",
            payment_rail="rtp",
            transaction_type="account_takeover_transfer",
            entry_mode="app",
            merchant_category="p2p_cashout",
            merchant_id="merchant-internal",
            merchant_name="Cashout Transfer",
            merchant_country=destination_country,
            source_user_id=victim,
            source_account_id=f"acct-{victim}",
            source_account_type="checking",
            source_bank_id=source_bank_id,
            source_bank_name=source_bank_name,
            source_available_balance=round(random.uniform(3500, 38000), 2),
            destination_user_id=random.choice(self.mule_ring),
            destination_account_id=f"acct-cashout-{random.randint(1, 8):03d}",
            destination_account_type="checking",
            destination_bank_id=destination_bank_id,
            destination_bank_name=destination_bank_name,
            destination_available_balance=round(random.uniform(10, 900), 2),
            device_id=self.shared_devices[2],
            device_trust_score=round(random.uniform(0.01, 0.18), 3),
            ip_address=self.shared_ips[2],
            session_id=f"ato-session-{index:08d}",
            geo_country="AE",
            geo_city="Dubai",
            source_country=source_country,
            destination_country=destination_country,
            kyc_level="full",
            customer_segment="affluent",
            velocity_5m=round(random.uniform(3.0, 11.0), 3),
            velocity_1h=round(random.uniform(10.0, 24.0), 3),
            shared_device_count=random.randint(2, 6),
            shared_ip_count=random.randint(2, 5),
            account_age_hours=round(random.uniform(1200, 19000), 2),
            recipient_created_hours=round(random.uniform(2, 36), 2),
            chargeback_ratio_90d=round(random.uniform(0.04, 0.11), 3),
            login_distance_km=round(random.uniform(2500, 10000), 2),
            failed_logins_24h=random.randint(6, 15),
            watchlist_hit=True,
            is_cross_border=True,
            narrative="Possible account takeover: new device, impossible travel, repeated failed logins, and immediate cash-out behavior.",
            scenario="account_takeover_cashout",
            synthetic_label=1.0,
        )

    def _smurfing_event(self, index: int) -> TransactionEvent:
        src_idx = random.randint(1, self.normal_user_count)
        destination_bank_id, destination_bank_name, destination_country = BANKS[4]
        amount = round(random.uniform(9300, 9950), 2)
        return TransactionEvent(
            transaction_id=f"txn-{index:08d}",
            event_ts=datetime.now(tz=UTC),
            amount=amount,
            channel="wire",
            payment_rail="swift",
            transaction_type="structured_wire",
            entry_mode="web",
            merchant_category="consulting",
            merchant_id="merchant-internal",
            merchant_name="External Beneficiary",
            merchant_country=destination_country,
            source_user_id=f"user-{src_idx:04d}",
            source_account_id=f"acct-{src_idx:04d}",
            source_account_type="business",
            source_bank_id=BANKS[2][0],
            source_bank_name=BANKS[2][1],
            source_available_balance=round(random.uniform(14000, 70000), 2),
            destination_user_id=f"user-smurf-{random.randint(1, 40):03d}",
            destination_account_id=f"acct-smurf-{random.randint(1, 40):03d}",
            destination_account_type="checking",
            destination_bank_id=destination_bank_id,
            destination_bank_name=destination_bank_name,
            destination_available_balance=round(random.uniform(50, 1800), 2),
            device_id=f"device-{random.randint(1, 420):04d}",
            device_trust_score=round(random.uniform(0.25, 0.58), 3),
            ip_address=f"198.51.100.{random.randint(40, 110)}",
            session_id=f"struct-session-{index:08d}",
            geo_country="GB",
            geo_city="London",
            source_country="GB",
            destination_country=destination_country,
            kyc_level="full",
            customer_segment="smb",
            velocity_5m=round(random.uniform(2.8, 8.4), 3),
            velocity_1h=round(random.uniform(8.0, 18.0), 3),
            shared_device_count=random.randint(1, 3),
            shared_ip_count=random.randint(1, 4),
            account_age_hours=round(random.uniform(700, 9500), 2),
            recipient_created_hours=round(random.uniform(4, 120), 2),
            chargeback_ratio_90d=round(random.uniform(0.01, 0.08), 3),
            login_distance_km=round(random.uniform(40, 2200), 2),
            failed_logins_24h=random.randint(0, 4),
            is_cross_border=True,
            narrative="Repeated transfers structured just below review thresholds and sent to newly created external beneficiaries.",
            scenario="structuring_smurfing",
            synthetic_label=1.0,
        )


async def publish_events(total_events: int, interval_ms: int) -> None:
    settings = get_settings()
    archive_path = settings.event_archive
    archive_path.parent.mkdir(parents=True, exist_ok=True)

    producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
    )
    event_factory = FraudEventFactory()

    await producer.start()
    try:
        with archive_path.open("a", encoding="utf-8") as archive:
            for index in range(1, total_events + 1):
                event = event_factory.build(index)
                payload = event.model_dump(mode="json")
                await producer.send_and_wait(settings.kafka_topic, payload)
                archive.write(json.dumps(payload) + "\n")
                await asyncio.sleep(interval_ms / 1000)
    finally:
        await producer.stop()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Publish synthetic transaction events into Kafka.")
    parser.add_argument("--events", type=int, default=500, help="Number of events to emit.")
    parser.add_argument("--interval-ms", type=int, default=25, help="Delay between events in milliseconds.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    asyncio.run(publish_events(total_events=args.events, interval_ms=args.interval_ms))


if __name__ == "__main__":
    main()
