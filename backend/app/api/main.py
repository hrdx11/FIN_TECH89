from __future__ import annotations

from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.models.events import DashboardResponse, HealthResponse, InvestigationResponse, TransactionFeedItem
from app.services.runtime import AppRuntime


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    runtime = AppRuntime(settings)
    await runtime.start()
    app.state.runtime = runtime
    yield
    await runtime.stop()


app = FastAPI(
    title="Fraud Graph Command Center API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _runtime(request: Request) -> AppRuntime:
    return request.app.state.runtime


@app.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    runtime = _runtime(request)
    memgraph_status = runtime.repository.healthcheck()
    status = "ok" if memgraph_status == "ok" else "degraded"
    return HealthResponse(status=status, memgraph=memgraph_status)


@app.get("/api/dashboard", response_model=DashboardResponse)
def dashboard(request: Request) -> DashboardResponse:
    return _runtime(request).repository.fetch_dashboard()


@app.get("/api/transactions", response_model=list[TransactionFeedItem])
def transactions(request: Request) -> list[TransactionFeedItem]:
    return _runtime(request).repository.fetch_recent_transactions()


@app.get("/api/alerts/{alert_id}", response_model=InvestigationResponse)
def alert_details(alert_id: str, request: Request) -> InvestigationResponse:
    alert = _runtime(request).repository.fetch_alert(alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found.")
    return alert


@app.post("/api/investigate/{transaction_id}", response_model=InvestigationResponse)
def investigate(transaction_id: str, request: Request) -> InvestigationResponse:
    runtime = _runtime(request)
    risk_score = runtime.repository.fetch_transaction_score(transaction_id)
    if risk_score is None:
        raise HTTPException(status_code=404, detail="Transaction not found or not scored yet.")

    risk_factors = runtime.repository.fetch_transaction_risk_factors(transaction_id)
    alert_id = runtime.workflow.run(transaction_id, risk_score, runtime.settings.graph_hops, risk_factors)
    alert = runtime.repository.fetch_alert(alert_id)
    if alert is None:
        raise HTTPException(status_code=500, detail="Investigation report could not be created.")
    return alert


def run() -> None:
    uvicorn.run("app.api.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    run()
