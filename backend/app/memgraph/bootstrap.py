from __future__ import annotations

from gqlalchemy import Memgraph

from app.core.config import get_settings


INDEXES = [
    "CREATE INDEX ON :User(id);",
    "CREATE INDEX ON :Account(id);",
    "CREATE INDEX ON :Bank(id);",
    "CREATE INDEX ON :Device(id);",
    "CREATE INDEX ON :IP(address);",
    "CREATE INDEX ON :Merchant(id);",
    "CREATE INDEX ON :Transaction(id);",
    "CREATE INDEX ON :RiskAlert(id);",
]


def _connect() -> Memgraph:
    settings = get_settings()
    return Memgraph(
        host=settings.memgraph_host,
        port=settings.memgraph_port,
        username=settings.memgraph_username or None,
        password=settings.memgraph_password or None,
    )


def ensure_indexes(database: Memgraph) -> None:
    for query in INDEXES:
        try:
            database.execute(query)
        except Exception:
            continue


def ensure_stream(database: Memgraph) -> None:
    settings = get_settings()
    try:
        stream_rows = list(database.execute_and_fetch("SHOW STREAMS;"))
    except Exception:
        stream_rows = []

    if not any(row.get("name") == "fraud_transactions_stream" for row in stream_rows):
        database.execute(
            f"""
            CREATE KAFKA STREAM fraud_transactions_stream
            TOPICS {settings.kafka_topic}
            TRANSFORM fraud_stream.ingest_transaction
            BOOTSTRAP_SERVERS "{settings.kafka_bootstrap_servers}";
            """
        )

    try:
        database.execute("START STREAM fraud_transactions_stream;")
    except Exception:
        pass


def main() -> None:
    database = _connect()
    ensure_indexes(database)
    ensure_stream(database)


if __name__ == "__main__":
    main()
