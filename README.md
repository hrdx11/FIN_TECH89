# Real-Time Graph-Based Fraud Detection System

Hackathon-grade boilerplate for a graph-native fraud stack with explicit handoffs:

1. `Kafka` ingests synthetic financial events.
2. `Memgraph` consumes the stream through a Python `@mgp.transformation` module and materializes a live fraud graph.
3. `PyTorch Geometric` scores each transaction edge with a `GraphSAGE` model using localized graph structure and `LinkNeighborLoader`.
4. `LangGraph` orchestrates a supervisor, retrieval, and analyzer workflow to generate a human-readable Suspicious Activity Report.
5. `React + Tailwind + shadcn/ui + react-force-graph-3d` renders the live graph and the generated explanation.

## Structure

```text
FIN_Tech/
├─ backend/
│  ├─ app/
│  │  ├─ api/
│  │  ├─ core/
│  │  ├─ graph_ml/
│  │  ├─ memgraph/
│  │  ├─ models/
│  │  ├─ orchestrator/
│  │  ├─ services/
│  │  └─ streaming/
│  └─ pyproject.toml
├─ frontend/
│  ├─ src/
│  │  ├─ components/
│  │  ├─ hooks/
│  │  └─ lib/
│  └─ package.json
├─ .env.example
└─ docker-compose.yml
```

## Data Flow

### 1. Streaming ingestion

- Producer: [`backend/app/streaming/producer.py`](./backend/app/streaming/producer.py)
- Memgraph transformation: [`backend/app/memgraph/transformations/fraud_stream.py`](./backend/app/memgraph/transformations/fraud_stream.py)
- Stream bootstrap: [`backend/app/memgraph/bootstrap.py`](./backend/app/memgraph/bootstrap.py)

Each JSON event is mapped into:

- `User`
- `Account`
- `Device`
- `IP`
- `Transaction`
- `TRANSFERS_TO`, `USES_DEVICE`, `USES_IP`, `ORIGIN_ACCOUNT`, `DESTINATION_ACCOUNT`, `INITIATED`, `BENEFITS`

### 2. Graph ML

- Model: [`backend/app/graph_ml/model.py`](./backend/app/graph_ml/model.py)
- Dataset builders: [`backend/app/graph_ml/dataset.py`](./backend/app/graph_ml/dataset.py)
- Training loop: [`backend/app/graph_ml/train.py`](./backend/app/graph_ml/train.py)
- Online scorer: [`backend/app/graph_ml/scoring.py`](./backend/app/graph_ml/scoring.py)

Offline training uses historical JSONL event snapshots. Online scoring rebuilds an ego-network from Memgraph and assigns a real-time risk score to the `TRANSFERS_TO` edge and its `Transaction` node.

### 3. Agentic investigation

- LangGraph workflow: [`backend/app/orchestrator/workflow.py`](./backend/app/orchestrator/workflow.py)

Routing logic:

- `risk_score <= threshold`: persist score only
- `risk_score > threshold`: supervisor routes to retrieval
- retrieval agent: pulls `$n`-hop graph evidence with guarded Cypher access
- analyzer agent: converts graph evidence into a concise Suspicious Activity Report
- report is stored on a `RiskAlert` node linked to the suspicious transaction

### 4. Frontend

- App shell: [`frontend/src/App.tsx`](./frontend/src/App.tsx)
- Graph scene: [`frontend/src/components/dashboard/GraphCanvas.tsx`](./frontend/src/components/dashboard/GraphCanvas.tsx)
- Side panel: [`frontend/src/components/dashboard/InvestigationPanel.tsx`](./frontend/src/components/dashboard/InvestigationPanel.tsx)

The UI defaults to a clean macro view, highlights only high-risk entities in saturated red, and lazily fetches investigation details when a flagged node is clicked.

## Quickstart

### Infra

```powershell
cd FIN_Tech
docker compose up -d kafka memgraph memgraph-lab
```

### Backend

Recommended Python target for the graph ML stack is `3.11` or `3.12`.

```powershell
cd FIN_Tech\backend
python -m venv .venv
.venv\Scripts\activate
pip install -e .
copy ..\.env.example .env
python -m app.memgraph.bootstrap
uvicorn app.api.main:app --reload --port 8000
```

In a second terminal:

```powershell
cd FIN_Tech\backend
.venv\Scripts\activate
python -m app.streaming.producer --events 2500 --interval-ms 20
```

### Frontend

```powershell
cd FIN_Tech\frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Notes

- The scorer falls back to a deterministic graph heuristic when no trained checkpoint exists, so the demo still runs end-to-end.
- The retrieval agent only receives a guarded read-only Cypher tool.
- Memgraph Lab is included for direct graph inspection during demos.
