from __future__ import annotations

import asyncio
import logging

from app.core.config import Settings
from app.graph_ml.scoring import HybridRiskScorer
from app.memgraph.repository import MemgraphRepository
from app.orchestrator.workflow import FraudInvestigationWorkflow


logger = logging.getLogger(__name__)


class FraudRuntimePipeline:
    def __init__(
        self,
        settings: Settings,
        repository: MemgraphRepository,
        scorer: HybridRiskScorer,
        workflow: FraudInvestigationWorkflow,
    ) -> None:
        self.settings = settings
        self.repository = repository
        self.scorer = scorer
        self.workflow = workflow
        self._stop_event = asyncio.Event()

    async def run_forever(self) -> None:
        while not self._stop_event.is_set():
            await asyncio.to_thread(self.process_pending_transactions)
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=self.settings.poll_interval_sec)
            except TimeoutError:
                continue

    def stop(self) -> None:
        self._stop_event.set()

    def process_pending_transactions(self) -> int:
        processed = 0
        for transaction_id in self.repository.fetch_pending_transactions():
            try:
                sample = self.repository.fetch_realtime_sample(transaction_id, self.settings.graph_hops)
                if sample is None:
                    continue
                result = self.scorer.score(sample)
                self.repository.mark_transaction_scored(
                    transaction_id=transaction_id,
                    risk_score=result.risk_probability,
                    scorer_version=result.scorer_version,
                    behavioral_score=result.behavioral_probability,
                    graph_score=result.graph_probability,
                    risk_factors=result.risk_factors,
                )
                if result.risk_probability >= self.settings.risk_threshold:
                    self.workflow.run(
                        transaction_id,
                        result.risk_probability,
                        self.settings.graph_hops,
                        result.risk_factors,
                    )
                processed += 1
            except Exception as exc:
                logger.exception("Failed to process transaction %s: %s", transaction_id, exc)
        return processed
