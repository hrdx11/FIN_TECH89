from __future__ import annotations

import asyncio

from app.core.config import Settings
from app.graph_ml.scoring import HybridRiskScorer
from app.memgraph.repository import MemgraphRepository
from app.orchestrator.workflow import FraudInvestigationWorkflow
from app.services.demo_repository import DemoRepository
from app.services.pipeline import FraudRuntimePipeline


class AppRuntime:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.live_mode = True
        try:
            repository = MemgraphRepository(settings)
            if repository.healthcheck() != "ok":
                raise RuntimeError("Memgraph is unavailable.")
            self.repository = repository
        except Exception:
            self.repository = DemoRepository(settings)
            self.live_mode = False
        self.scorer = HybridRiskScorer(settings.model_checkpoint_path)
        self.workflow = FraudInvestigationWorkflow(settings, self.repository)
        self.pipeline = (
            FraudRuntimePipeline(settings, self.repository, self.scorer, self.workflow)
            if self.live_mode
            else None
        )
        self._task: asyncio.Task[None] | None = None

    async def start(self) -> None:
        if self.pipeline is not None:
            self._task = asyncio.create_task(self.pipeline.run_forever())

    async def stop(self) -> None:
        if self.pipeline is not None:
            self.pipeline.stop()
        if self._task is not None:
            await self._task
