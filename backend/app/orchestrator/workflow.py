from __future__ import annotations

import json
from typing import TypedDict

try:
    from langchain.chat_models import init_chat_model
    from langchain_core.tools import tool
    from langchain_memgraph import MemgraphToolkit
    from langchain_memgraph.graphs.memgraph import Memgraph as LangChainMemgraph
    from langgraph.graph import END, START, StateGraph
    from langgraph.prebuilt import create_react_agent

    LANGGRAPH_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency in demo mode
    init_chat_model = None
    tool = None
    MemgraphToolkit = None
    LangChainMemgraph = None
    StateGraph = None
    create_react_agent = None
    START = "__start__"
    END = "__end__"
    LANGGRAPH_AVAILABLE = False

from app.core.config import Settings
from app.memgraph.repository import MemgraphRepository


WRITE_KEYWORDS = (
    "CREATE",
    "MERGE",
    "DELETE",
    "DETACH",
    "SET",
    "REMOVE",
    "DROP",
    "START STREAM",
    "STOP STREAM",
)


class InvestigationState(TypedDict, total=False):
    transaction_id: str
    risk_score: float
    hop_depth: int
    risk_factors: list[str]
    retrieval_payload: str
    report_text: str
    alert_id: str
    should_investigate: bool


class FraudInvestigationWorkflow:
    def __init__(self, settings: Settings, repository: MemgraphRepository) -> None:
        self.settings = settings
        self.repository = repository
        self.llm = self._build_llm()
        self._graph = self._build_graph() if self.llm is not None else None

    def run(self, transaction_id: str, risk_score: float, hop_depth: int, risk_factors: list[str] | None = None) -> str:
        if self._graph is None:
            factors = risk_factors or []
            report = self._fallback_report(transaction_id, risk_score, factors)
            return self.repository.upsert_alert(transaction_id, risk_score, report, None, factors)

        result = self._graph.invoke(
            {
                "transaction_id": transaction_id,
                "risk_score": risk_score,
                "hop_depth": hop_depth,
                "risk_factors": risk_factors or [],
            }
        )
        return str(result["alert_id"])

    def _build_llm(self):
        if not LANGGRAPH_AVAILABLE or init_chat_model is None:
            return None
        if self.settings.llm_provider == "anthropic":
            if not self.settings.anthropic_api_key:
                return None
            return init_chat_model(
                self.settings.anthropic_model,
                model_provider="anthropic",
                temperature=0,
            )

        if not self.settings.openai_api_key:
            return None

        return init_chat_model(
            self.settings.openai_model,
            model_provider="openai",
            temperature=0,
        )

    def _build_graph(self):
        if not LANGGRAPH_AVAILABLE or StateGraph is None:
            return None
        assert self.llm is not None
        state_graph = StateGraph(InvestigationState)
        state_graph.add_node("supervisor", self._supervisor_agent)
        state_graph.add_node("retrieval", self._retrieval_agent)
        state_graph.add_node("analysis", self._analysis_agent)
        state_graph.add_node("persist", self._persist_alert)

        state_graph.add_edge(START, "supervisor")
        state_graph.add_conditional_edges(
            "supervisor",
            self._route_from_supervisor,
            {"retrieve": "retrieval", "stop": END},
        )
        state_graph.add_edge("retrieval", "analysis")
        state_graph.add_edge("analysis", "persist")
        state_graph.add_edge("persist", END)
        return state_graph.compile()

    def _supervisor_agent(self, state: InvestigationState) -> InvestigationState:
        return {"should_investigate": state["risk_score"] >= self.settings.risk_threshold}

    def _route_from_supervisor(self, state: InvestigationState) -> str:
        return "retrieve" if state["should_investigate"] else "stop"

    def _retrieval_agent(self, state: InvestigationState) -> InvestigationState:
        assert self.llm is not None

        graph = LangChainMemgraph(
            url=self.settings.memgraph_uri,
            username=self.settings.memgraph_username or None,
            password=self.settings.memgraph_password or None,
            refresh_schema=False,
        )
        toolkit = MemgraphToolkit(db=graph, llm=self.llm)
        query_tool = next(tool_item for tool_item in toolkit.get_tools() if "query" in tool_item.name.lower())

        @tool("guarded_memgraph_query")
        def guarded_memgraph_query(query: str) -> str:
            """Execute read-only Cypher against Memgraph."""
            _assert_read_only(query)
            result = query_tool.invoke({"query": query})
            return json.dumps(result, default=str)

        retrieval_agent = create_react_agent(
            self.llm,
            [guarded_memgraph_query],
            prompt=(
                "You are the retrieval agent in a fraud investigation graph. "
                "Use the guarded_memgraph_query tool exactly once, execute a read-only "
                "n-hop Cypher query around the supplied transaction, and return strict JSON "
                "with keys: transaction, suspicious_signals, shared_artifacts, paths, summary."
            ),
        )

        depth = max(1, min(int(state["hop_depth"]), 4))
        cypher = _build_retrieval_query(depth)
        request = (
            f"Investigate transaction {state['transaction_id']}. Run this Cypher query exactly as written:\n"
            f"{cypher}\n"
            "Use parameters as: "
            f'{{"transaction_id": "{state["transaction_id"]}"}}'
        )
        result = retrieval_agent.invoke({"messages": [{"role": "user", "content": request}]})
        return {"retrieval_payload": _content_to_text(result.get("messages", []))}

    def _analysis_agent(self, state: InvestigationState) -> InvestigationState:
        assert self.llm is not None

        prompt = (
            "You are the analyzer agent in a financial crime command center. "
            "Convert the supplied graph evidence into a concise Suspicious Activity Report. "
            "Explain the fraud ring, the suspicious structural indicators, and why the risk "
            "score justifies analyst intervention. Keep the answer under 250 words.\n\n"
            f"Transaction ID: {state['transaction_id']}\n"
            f"Risk Score: {state['risk_score']:.3f}\n"
            f"Behavioral Signals: {state.get('risk_factors', [])}\n"
            f"Retrieved Evidence: {state.get('retrieval_payload', '')}"
        )
        response = self.llm.invoke(prompt)
        return {"report_text": _content_to_text([response])}

    def _persist_alert(self, state: InvestigationState) -> InvestigationState:
        alert_id = self.repository.upsert_alert(
            transaction_id=state["transaction_id"],
            risk_score=float(state["risk_score"]),
            report=state.get(
                "report_text",
                self._fallback_report(state["transaction_id"], state["risk_score"], state.get("risk_factors", [])),
            ),
            evidence=state.get("retrieval_payload"),
            risk_factors=state.get("risk_factors", []),
        )
        return {"alert_id": alert_id}

    @staticmethod
    def _fallback_report(transaction_id: str, risk_score: float, risk_factors: list[str]) -> str:
        factor_text = "; ".join(risk_factors[:4]) if risk_factors else "concentrated graph anomalies"
        return (
            f"Suspicious Activity Report\n\n"
            f"Transaction {transaction_id} breached the automated risk threshold with a score of {risk_score:.2f}. "
            f"The localized graph and behavioral engine identified {factor_text}. "
            "This is consistent with mule-account coordination, account takeover, or layered movement of funds. "
            "Analysts should review the linked accounts, device history, and rapid transfer cadence immediately."
        )


def _assert_read_only(query: str) -> None:
    upper_query = query.upper()
    if any(keyword in upper_query for keyword in WRITE_KEYWORDS):
        raise ValueError("Only read-only Cypher is allowed in the retrieval agent.")


def _build_retrieval_query(depth: int) -> str:
    return f"""
MATCH path = (tx:Transaction {{id: $transaction_id}})-[*1..{depth}]-(entity)
WITH tx, collect(DISTINCT entity) AS entities, collect(DISTINCT relationships(path)) AS raw_paths
RETURN
  tx {{ .* }} AS transaction,
  [entity IN entities |
    {{
      id: coalesce(entity.id, entity.address, toString(id(entity))),
      labels: labels(entity),
      properties: properties(entity)
    }}
  ] AS entities,
  [path_rels IN raw_paths |
    [rel IN path_rels |
      {{
        type: type(rel),
        source: coalesce(startNode(rel).id, startNode(rel).address, toString(id(startNode(rel)))),
        target: coalesce(endNode(rel).id, endNode(rel).address, toString(id(endNode(rel)))),
        properties: properties(rel)
      }}
    ]
  ] AS paths;
""".strip()


def _content_to_text(messages: list[object]) -> str:
    if not messages:
        return ""

    last_message = messages[-1]
    content = getattr(last_message, "content", last_message)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        output: list[str] = []
        for chunk in content:
            if isinstance(chunk, dict) and "text" in chunk:
                output.append(str(chunk["text"]))
            else:
                output.append(str(chunk))
        return "\n".join(output)
    return str(content)
