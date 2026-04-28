from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    memgraph_host: str = Field(default="127.0.0.1", alias="MEMGRAPH_HOST")
    memgraph_port: int = Field(default=7687, alias="MEMGRAPH_PORT")
    memgraph_uri: str = Field(default="bolt://127.0.0.1:7687", alias="MEMGRAPH_URI")
    memgraph_username: str = Field(default="", alias="MEMGRAPH_USERNAME")
    memgraph_password: str = Field(default="", alias="MEMGRAPH_PASSWORD")

    kafka_bootstrap_servers: str = Field(default="127.0.0.1:9092", alias="KAFKA_BOOTSTRAP_SERVERS")
    kafka_topic: str = Field(default="fraud.transactions", alias="KAFKA_TOPIC")

    risk_threshold: float = Field(default=0.85, alias="RISK_THRESHOLD")
    graph_hops: int = Field(default=2, alias="GRAPH_HOPS")
    poll_interval_sec: float = Field(default=3.0, alias="POLL_INTERVAL_SEC")
    dashboard_transaction_limit: int = Field(default=60, alias="DASHBOARD_TRANSACTION_LIMIT")
    dashboard_max_links: int = Field(default=220, alias="DASHBOARD_MAX_LINKS")

    llm_provider: str = Field(default="openai", alias="LLM_PROVIDER")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-5.5", alias="OPENAI_MODEL")
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(default="claude-3-7-sonnet-latest", alias="ANTHROPIC_MODEL")

    model_checkpoint: str = Field(default="artifacts/models/fraud_graphsage.pt", alias="MODEL_CHECKPOINT")
    event_archive_path: str = Field(default="artifacts/events.jsonl", alias="EVENT_ARCHIVE_PATH")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def model_checkpoint_path(self) -> Path:
        return Path(self.model_checkpoint)

    @property
    def event_archive(self) -> Path:
        return Path(self.event_archive_path)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

