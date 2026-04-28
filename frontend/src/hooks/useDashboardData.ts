import { useDeferredValue, useEffect, useState } from "react";
import { toast } from "sonner";

import { localDashboardState, localReportsCache, processLiveEvent } from "../lib/local-store";
import type { DashboardResponse, InvestigationResponse, TransactionFeedItem } from "../lib/types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

// Maintain a mutable cache of reports so local reports persist across renders
let activeReportsCache = { ...localReportsCache };

export function useDashboardData() {
  const [data, setData] = useState<DashboardResponse>(localDashboardState);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const deferredData = useDeferredValue(data);

  useEffect(() => {
    let cancelled = false;

    async function loadDashboard() {
      try {
        const response = await fetch(`${API_BASE_URL}/api/dashboard`);
        if (!response.ok) {
          throw new Error(`Dashboard request failed: ${response.status}`);
        }
        const payload = (await response.json()) as DashboardResponse;
        if (!cancelled) {
          setData(localDashboardState);
          setError(null);
        }
      } catch (requestError) {
        if (!cancelled) {
          setError(requestError instanceof Error ? requestError.message : "Backend unavailable. Operating via local event cache.");
          setData(localDashboardState);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void loadDashboard();

    // Start Live Event Loop
    const simInterval = window.setInterval(() => {
      if (!cancelled) {
        const sim = processLiveEvent();
        
        if (sim.report) {
          activeReportsCache[sim.report.alert_id] = sim.report;
          activeReportsCache[`alert-${sim.transaction.transaction_id}`] = sim.report;
        }

        if (sim.alert) {
          toast.error(`High Risk Anomaly Detected`, {
            description: `Scenario: ${sim.alert.scenario.replace(/_/g, " ")} | Risk: ${Math.round(sim.alert.risk_score * 100)}%`,
            style: { background: '#111', color: '#00FF66', border: '1px solid #00FF66', borderRadius: 0, fontFamily: 'monospace' }
          });
        }

        setData((prev) => {
          const newTransactions = [sim.transaction, ...prev.transactions].slice(0, 100);
          const newNodes = [sim.node, ...prev.nodes].slice(0, 200);
          const newAlerts = sim.alert ? [sim.alert, ...prev.alerts] : prev.alerts;
          
          return {
            ...prev,
            transactions: newTransactions,
            nodes: newNodes,
            alerts: newAlerts,
            summary: {
              ...prev.summary,
              total_transactions: prev.summary.total_transactions + 1,
              active_alerts: newAlerts.length,
              average_risk: (prev.summary.average_risk * 0.95) + (sim.transaction.risk_score * 0.05),
              high_risk_transactions: prev.summary.high_risk_transactions + (sim.transaction.risk_score >= 0.85 ? 1 : 0),
              total_exposure_usd: prev.summary.total_exposure_usd + sim.transaction.amount
            }
          };
        });
      }
    }, 4000);

    return () => {
      cancelled = true;
      window.clearInterval(simInterval);
    };
  }, []);

  async function refresh() {
    // Usually would fetch, but in sim mode we just trigger a loading state blip
    setLoading(true);
    setTimeout(() => setLoading(false), 600);
  }

  async function fetchAlert(alertId: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/alerts/${alertId}`);
      if (!response.ok) {
        throw new Error(`Alert request failed: ${response.status}`);
      }
      return (await response.json()) as InvestigationResponse;
    } catch {
      return generatedReportsCache[alertId] ?? null;
    }
  }

  async function investigateTransaction(transactionId: string) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/investigate/${transactionId}`, {
        method: "POST",
      });
      if (!response.ok) {
        throw new Error(`Investigation request failed: ${response.status}`);
      }
      return (await response.json()) as InvestigationResponse;
    } catch {
      return generatedReportsCache[`alert-${transactionId}`] ?? null;
    }
  }

  function getTransaction(transactionId: string): TransactionFeedItem | null {
    return deferredData.transactions.find((transaction) => transaction.transaction_id === transactionId) ?? null;
  }

  function resolveAlert(alertId: string) {
    setData((prev) => {
      const newAlerts = prev.alerts.filter((a) => a.id !== alertId);
      return {
        ...prev,
        alerts: newAlerts,
        summary: {
          ...prev.summary,
          active_alerts: newAlerts.length
        }
      };
    });
  }

  return {
    data: deferredData,
    error,
    fetchAlert,
    getTransaction,
    investigateTransaction,
    loading,
    refresh,
    resolveAlert,
  };
}
