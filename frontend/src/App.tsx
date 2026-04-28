import { useState, useMemo, useTransition, useEffect } from "react";
import { motion, AnimatePresence } from "motion/react";
import { Toaster } from "sonner";
import {
  Activity,
  ShieldAlert,
  Zap,
  Search,
  AlertTriangle,
  Settings,
  Home,
  Plus,
  Bell,
  LayoutGrid,
  PieChart,
} from "lucide-react";

import { StatCard } from "./components/ui/StatCard";
import { AnomalyItem } from "./components/ui/AnomalyItem";
import { Visualizer } from "./components/dashboard/Visualizer";
import { DashboardCharts } from "./components/dashboard/Charts";
import { TransactionFeed } from "./components/dashboard/TransactionFeed";
import { InvestigationPanel } from "./components/dashboard/InvestigationPanel";
import { TransactionalView } from "./components/dashboard/TransactionalView";
import { GuidelinesView } from "./components/dashboard/GuidelinesView";
import { useDashboardData } from "./hooks/useDashboardData";
import { cn } from "./lib/utils";
import type {
  DashboardNode,
  InvestigationResponse,
  TransactionFeedItem,
} from "./lib/types";

export default function App() {
  const { data, error, fetchAlert, investigateTransaction, loading, refresh, resolveAlert } = useDashboardData();
  const [selectedNode, setSelectedNode] = useState<DashboardNode | null>(null);
  const [selectedReport, setSelectedReport] = useState<InvestigationResponse | null>(null);
  const [activeTab, setActiveTab] = useState("home");
  const [widgetOrder, setWidgetOrder] = useState(["visualizer", "charts"]);
  const [showAnomalies, setShowAnomalies] = useState(true);
  const [showBellDropdown, setShowBellDropdown] = useState(false);
  const [isPending, startTransition] = useTransition();
  const [search, setSearch] = useState("");
  const [minRisk, setMinRisk] = useState(0);
  const [riskThreshold, setRiskThreshold] = useState(0.85);

  // Simulated live risk index from actual data
  const [riskIndex, setRiskIndex] = useState(0);
  useEffect(() => {
    setRiskIndex(parseFloat((data.summary.average_risk * 100).toFixed(1)));
  }, [data.summary.average_risk]);
  useEffect(() => {
    const interval = setInterval(() => {
      setRiskIndex((prev) => {
        const change = (Math.random() - 0.5) * 0.5;
        return parseFloat((prev + change).toFixed(1));
      });
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const filteredTransactions = useMemo(() => {
    const normalizedSearch = search.trim().toLowerCase();
    return data.transactions.filter((t) => {
      if (t.risk_score < minRisk) return false;
      if (!normalizedSearch) return true;
      return `${t.transaction_id} ${t.scenario} ${t.source_account_id} ${t.destination_account_id}`
        .toLowerCase()
        .includes(normalizedSearch);
    });
  }, [data.transactions, search, minRisk]);

  function selectNode(node: DashboardNode) {
    setSelectedNode(node);
    if (node.alert_id) {
      startTransition(() => {
        void fetchAlert(node.alert_id!).then((report) => {
          setSelectedReport(report);
        });
      });
      return;
    }
    if (node.entity_type === "Transaction" && node.risk_score >= riskThreshold) {
      startTransition(() => {
        void investigateTransaction(node.id).then((report) => {
          setSelectedReport(report);
        });
      });
      return;
    }
    setSelectedReport(null);
  }

  function selectAlert(alertId: string) {
    const linkedNode = data.nodes.find((n) => n.alert_id === alertId) ?? null;
    if (linkedNode) {
      selectNode(linkedNode);
      return;
    }
    startTransition(() => {
      void fetchAlert(alertId).then((report) => {
        setSelectedNode(null);
        setSelectedReport(report);
      });
    });
  }

  function selectTransaction(transaction: TransactionFeedItem) {
    const linkedNode =
      data.nodes.find(
        (n) => n.id === transaction.transaction_id || n.alert_id === transaction.alert_id
      ) ?? null;
    if (linkedNode) {
      selectNode(linkedNode);
      return;
    }
    setSelectedNode(null);
    if (transaction.alert_id) {
      startTransition(() => {
        void fetchAlert(transaction.alert_id!).then((report) => {
          setSelectedReport(report);
        });
      });
      return;
    }
    if (transaction.risk_score >= riskThreshold) {
      startTransition(() => {
        void investigateTransaction(transaction.transaction_id).then((report) => {
          setSelectedReport(report);
        });
      });
      return;
    }
    setSelectedReport(null);
  }

  return (
    <div className="min-h-screen bg-bg text-white font-sans selection:bg-accent selection:text-black pb-24">
      <Toaster position="bottom-right" />
      {/* ═══ Top Header ═══ */}
      <header className="fixed top-0 left-0 right-0 z-50 bg-bg border-b border-border px-8 h-20 flex items-center justify-between">
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-accent animate-pulse shadow-[0_0_10px_#00FF66]" />
            <span className="label-micro font-bold">
              {error ? "Fallback Mode" : "Systems Operational"}
            </span>
          </div>
          <div className="hidden md:block w-px h-8 bg-border" />
          <h1 className="text-xl font-black italic tracking-tighter uppercase text-white leading-none">
            FraudLens<span className="text-accent underline decoration-2">_Sys</span>
          </h1>
        </div>

        <div className="flex items-center gap-8">
          <div className="hidden lg:block font-mono text-xs text-accent">
            {new Date().toISOString().split("T")[1].split(".")[0]} ISO:UTC
          </div>

          {/* Search bar */}
          <div className="hidden md:flex items-center gap-2 bg-surface border border-border px-3 py-2">
            <Search size={14} className="text-white/30" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search entities..."
              className="bg-transparent text-xs text-white outline-none w-32 placeholder:text-white/20 font-mono"
            />
          </div>

          <button
            onClick={refresh}
            className="bg-accent text-bg px-4 py-2 label-micro font-black hover:bg-white transition-colors flex items-center gap-2"
          >
            <Zap size={14} />
            {loading ? "Syncing..." : "Refresh"}
          </button>

          <div className="relative">
            <button 
              onClick={() => setShowBellDropdown(!showBellDropdown)}
              className="p-2 text-white/50 hover:text-white transition-colors relative"
            >
              <Bell size={20} />
              {data.summary.active_alerts > 0 && (
                <span className="absolute top-1 right-1 w-2 h-2 bg-accent" />
              )}
            </button>
            
            <AnimatePresence>
              {showBellDropdown && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 10 }}
                  className="absolute right-0 top-full mt-2 w-48 bg-surface border border-border shadow-2xl z-50 overflow-hidden"
                >
                  <div className="px-4 py-2 border-b border-border bg-white/5 text-[10px] uppercase font-bold text-white/50 tracking-widest">
                    Instruction Option
                  </div>
                  <button
                    onClick={() => {
                      setActiveTab("guidelines");
                      setShowBellDropdown(false);
                    }}
                    className="w-full text-left px-4 py-3 text-sm hover:bg-accent/10 hover:text-accent transition-colors border-l-2 border-transparent hover:border-accent"
                  >
                    View Guidelines
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </header>

      {/* ═══ Main Content ═══ */}
      <main className="max-w-7xl mx-auto pt-32 px-8 space-y-12">
        {/* ─── Hero Section ─── */}
        <section className="flex flex-col md:flex-row justify-between items-end gap-8 pb-12 border-b border-border">
          <motion.div initial={{ opacity: 0, x: -50 }} animate={{ opacity: 1, x: 0 }}>
            <div className="label-micro text-accent mb-4">
              Protocol: {error ? "FALLBACK_MOCK" : "LIVE_STREAM"} // FRAUD DETECTION ACTIVE
            </div>
            <h1 className="massive-title">
              CORE
              <br />
              STATE
            </h1>
            <div className="label-micro mt-4 opacity-40">
              Security Intelligence Interface · {data.summary.total_transactions.toLocaleString()} events processed
            </div>
          </motion.div>

          <div className="w-full md:w-auto grid grid-cols-1 sm:grid-cols-2 gap-4">
            <StatCard
              label="Danger Index"
              value={`${riskIndex}%`}
              variant="active"
            />
            <StatCard
              label="Active Alerts"
              value={data.summary.active_alerts.toString()}
              sublabel={`${data.summary.high_risk_transactions} high-risk txns`}
              icon={ShieldAlert}
              variant="danger"
            />
          </div>
        </section>

        {activeTab === "home" && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
            {/* Left Column - Widgets */}
            <div className="lg:col-span-8 space-y-8">
              <AnimatePresence mode="popLayout">
                {widgetOrder.map((widget) => (
                  <motion.div
                    key={widget}
                    layout
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.95 }}
                  >
                    {widget === "visualizer" ? (
                      <Visualizer
                        nodes={data.nodes}
                        links={data.links}
                        activeNodeId={selectedNode?.id}
                        onSelectNode={selectNode}
                      />
                    ) : (
                      <DashboardCharts
                        scenarios={data.scenario_mix}
                        transactions={data.transactions}
                      />
                    )}
                  </motion.div>
                ))}
              </AnimatePresence>

              {/* Investigation Panel */}
              <InvestigationPanel
                node={selectedNode}
                report={selectedReport}
                loading={isPending}
                onResolve={(alertId) => {
                  resolveAlert(alertId);
                  if (selectedReport?.alert_id === alertId) {
                    setSelectedReport(null);
                    setSelectedNode(null);
                  }
                }}
              />
            </div>

            {/* ─── Right Sidebar ─── */}
            <div className="lg:col-span-4 space-y-8">
              <AnimatePresence>
                {showAnomalies && (
                  <motion.div
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: 20, width: 0 }}
                    className="bg-surface border border-border"
                  >
                    <div className="p-6 border-b border-border flex justify-between items-center">
                      <span className="label-micro">Alert Feed</span>
                      <span className="label-micro text-accent">Live</span>
                    </div>
                    <div className="divide-y divide-border max-h-[600px] overflow-y-auto">
                      {data.alerts.map((alert, idx) => (
                        <AnomalyItem
                          key={alert.id}
                          alert={alert}
                          index={idx}
                          onSelect={selectAlert}
                        />
                      ))}
                      {data.alerts.length === 0 && (
                        <div className="p-8 text-center">
                          <span className="label-micro opacity-40">No active alerts</span>
                        </div>
                      )}
                    </div>
                    <button
                      onClick={refresh}
                      className="w-full py-6 bg-accent text-bg text-[11px] font-black uppercase tracking-widest hover:bg-white transition-colors"
                    >
                      Extract Report
                    </button>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Stats sidebar */}
              <StatCard
                label="Network Integrity"
                value={`${(100 - data.summary.average_risk * 100).toFixed(1)}%`}
                sublabel={`Devices tracked: ${data.summary.connected_devices}`}
                icon={Activity}
              />
              <StatCard
                label="Total Exposure"
                value={`$${(data.summary.total_exposure_usd / 1_000_000).toFixed(1)}M`}
                sublabel={`${data.summary.cross_border_transactions} cross-border flows`}
                icon={Zap}
              />
            </div>
          </div>
        )}

        {/* ─── Conditional Rendering of Settings / Transactions / Guidelines ─── */}
        {activeTab === "settings" && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-surface border border-accent/20 p-8 space-y-8"
          >
            <div className="flex items-center gap-4">
              <LayoutGrid className="text-accent" />
              <h2 className="text-xl font-black uppercase tracking-widest">Dashboard Configuration</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-4 col-span-1 md:col-span-2">
                <span className="label-micro opacity-40">Risk Threshold (Legal vs Illegal Boundary)</span>
                <div className="flex items-center gap-4 bg-black/20 border border-border p-6">
                  <input 
                    type="range" 
                    min="0" 
                    max="100" 
                    value={riskThreshold * 100} 
                    onChange={(e) => setRiskThreshold(parseInt(e.target.value) / 100)}
                    className="flex-1 accent-accent cursor-pointer"
                  />
                  <div className="w-16 text-right font-mono font-bold text-accent text-xl">
                    {Math.round(riskThreshold * 100)}%
                  </div>
                </div>
                <p className="text-xs text-white/40 font-mono mt-2">
                  Transactions exceeding this risk threshold will be automatically classified as illegal anomalies and trigger mandatory investigation protocols.
                </p>
              </div>

              <div className="space-y-4">
                <span className="label-micro opacity-40">Primary Widget Order</span>
                <div className="flex gap-2">
                  <button
                    onClick={() => setWidgetOrder(["visualizer", "charts"])}
                    className={cn(
                      "flex-1 py-3 border text-[10px] font-bold uppercase",
                      widgetOrder[0] === "visualizer"
                        ? "border-accent text-accent bg-accent/5"
                        : "border-border text-white/40"
                    )}
                  >
                    Visual First
                  </button>
                  <button
                    onClick={() => setWidgetOrder(["charts", "visualizer"])}
                    className={cn(
                      "flex-1 py-3 border text-[10px] font-bold uppercase",
                      widgetOrder[0] === "charts"
                        ? "border-accent text-accent bg-accent/5"
                        : "border-border text-white/40"
                    )}
                  >
                    Metrics First
                  </button>
                </div>
              </div>

              <div className="space-y-4">
                <span className="label-micro opacity-40">Subsystem Visibility</span>
                <label className="flex items-center justify-between p-4 border border-border cursor-pointer hover:bg-white/5 transition-colors">
                  <span className="text-xs font-bold uppercase">Anomaly Sidebar</span>
                  <input
                    type="checkbox"
                    checked={showAnomalies}
                    onChange={(e) => setShowAnomalies(e.target.checked)}
                    className="w-4 h-4 accent-accent"
                  />
                </label>
              </div>
            </div>
          </motion.div>
        )}

        {activeTab === "transactions" && (
          <TransactionalView />
        )}

        {activeTab === "guidelines" && (
          <GuidelinesView />
        )}

        {/* ─── Transaction Feed (only in home) ─── */}
        {activeTab === "home" && (
          <TransactionFeed
            transactions={filteredTransactions}
            onSelectTransaction={selectTransaction}
          />
        )}
      </main>

      {/* ═══ Floating Action Button ═══ */}
      <button className="fixed bottom-28 right-6 w-14 h-14 bg-accent text-bg flex items-center justify-center shadow-[0_0_20px_rgba(0,255,102,0.4)] hover:scale-105 transition-transform z-40">
        <Plus size={28} />
      </button>

      {/* ═══ Bottom Nav ═══ */}
      <nav className="fixed bottom-0 left-0 right-0 z-50 bg-surface/90 backdrop-blur-xl border-t border-border h-20 px-12 flex items-center justify-between">
        {[
          { id: "home", icon: Home },
          { id: "search", icon: Search },
          { id: "transactions", icon: PieChart },
          { id: "alerts", icon: AlertTriangle },
          { id: "settings", icon: Settings },
        ].map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab(item.id)}
            className={`p-3 relative group transition-colors ${
              activeTab === item.id ? "text-accent" : "text-white/40 hover:text-white"
            }`}
          >
            <item.icon size={24} />
            {activeTab === item.id && (
              <motion.div
                layoutId="nav-glow"
                className="absolute inset-0 bg-accent/5 -z-10"
                transition={{ type: "spring", bounce: 0.2, duration: 0.6 }}
              />
            )}
            {activeTab === item.id && (
              <motion.div
                layoutId="nav-indicator"
                className="absolute -top-3 left-1/2 -translate-x-1/2 w-1.5 h-1.5 bg-accent"
              />
            )}
          </button>
        ))}
      </nav>
    </div>
  );
}
