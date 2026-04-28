import { motion, AnimatePresence } from "motion/react";
import { ShieldAlert, FileText, AlertTriangle, Lock, Ban, Activity } from "lucide-react";
import { toast } from "sonner";
import { cn } from "../../lib/utils";
import type { DashboardNode, InvestigationResponse } from "../../lib/types";

interface InvestigationPanelProps {
  node: DashboardNode | null;
  report: InvestigationResponse | null;
  loading: boolean;
  onResolve?: (alertId: string) => void;
}

export function InvestigationPanel({ node, report, loading, onResolve }: InvestigationPanelProps) {
  return (
    <div className="bg-surface border border-border min-h-[400px]">
      <div className="p-6 border-b border-border flex items-center gap-2">
        <FileText size={14} className="text-accent" />
        <span className="label-micro">Investigation Report</span>
      </div>

      <AnimatePresence mode="wait">
        {loading ? (
          <motion.div
            key="loading"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="flex flex-col items-center justify-center py-20 gap-4"
          >
            <div className="w-8 h-8 border-2 border-accent border-t-transparent animate-spin" />
            <span className="label-micro text-accent">Generating LangGraph Narrative...</span>
          </motion.div>
        ) : report ? (
          <motion.div
            key="report"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="p-6 space-y-6"
          >
            {/* Header */}
            <div className="flex items-center justify-between">
              <div>
                <span className="label-micro text-accent">{report.alert_id}</span>
                <h3 className="text-lg font-black uppercase tracking-tight mt-1">
                  {report.transaction_details?.scenario?.toString().replace(/_/g, " ") ?? "Investigation"}
                </h3>
              </div>
              <div className={cn(
                "px-4 py-2 font-mono text-sm font-bold border-l-2",
                report.risk_score >= 0.85 ? "border-danger text-danger" : "border-accent text-accent"
              )}>
                {Math.round(report.risk_score * 100)}%
              </div>
            </div>

            {/* Report body */}
            <div className="border-l-2 border-accent/30 pl-4">
              <p className="text-xs text-white/70 leading-relaxed">{report.report}</p>
            </div>

            {/* Risk factors */}
            {report.risk_factors.length > 0 && (
              <div className="space-y-3">
                <div className="flex items-center gap-2">
                  <AlertTriangle size={12} className="text-danger" />
                  <span className="label-micro">Risk Factors</span>
                </div>
                <div className="space-y-2">
                  {report.risk_factors.map((factor, i) => (
                    <motion.div
                      key={i}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: i * 0.1 }}
                      className="flex items-start gap-3 p-3 bg-black/30 border border-white/5"
                    >
                      <div className="w-1 h-1 bg-danger mt-1.5 shrink-0" />
                      <span className="text-[11px] text-white/60 leading-tight">{factor}</span>
                    </motion.div>
                  ))}
                </div>
              </div>
            )}

            {/* Related entities */}
            {report.related_entities.length > 0 && (
              <div className="space-y-3">
                <span className="label-micro">Linked Entities</span>
                <div className="grid grid-cols-1 gap-2">
                  {report.related_entities.map((entity) => (
                    <div
                      key={entity.id}
                      className="flex items-center justify-between p-3 border border-white/5 bg-black/20"
                    >
                      <div className="flex items-center gap-3">
                        <div className="w-2 h-2 bg-accent" />
                        <span className="font-mono text-[10px] text-white">{entity.id}</span>
                      </div>
                      <span className="text-[9px] font-mono text-white/30 uppercase">
                        {entity.labels.join(" · ")}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Action Matrix */}
            {report.status === "open" && (
              <div className="space-y-3 pt-6 border-t border-border mt-6">
                <span className="label-micro">Take Action</span>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    onClick={() => {
                      toast.success("Account Frozen", { description: "The source account has been frozen." });
                      onResolve?.(report.alert_id);
                    }}
                    className="flex items-center justify-center gap-2 py-3 bg-danger/10 text-danger border border-danger/30 hover:bg-danger hover:text-white transition-colors text-xs font-bold uppercase"
                  >
                    <Lock size={14} /> Freeze Account
                  </button>
                  <button
                    onClick={() => {
                      toast.success("IP Blocked", { description: "Associated IP addresses have been blocked." });
                      onResolve?.(report.alert_id);
                    }}
                    className="flex items-center justify-center gap-2 py-3 bg-white/5 text-white/70 border border-white/10 hover:bg-white hover:text-black transition-colors text-xs font-bold uppercase"
                  >
                    <Ban size={14} /> Block IP
                  </button>
                  <button
                    onClick={() => {
                      toast.success("Alert Dismissed", { description: "This alert has been marked as a false positive." });
                      onResolve?.(report.alert_id);
                    }}
                    className="col-span-2 flex items-center justify-center gap-2 py-3 bg-accent/10 text-accent border border-accent/30 hover:bg-accent hover:text-black transition-colors text-xs font-bold uppercase"
                  >
                    <Activity size={14} /> Dismiss & Clear
                  </button>
                </div>
              </div>
            )}
          </motion.div>
        ) : (
          <motion.div
            key="empty"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="flex flex-col items-center justify-center py-20 gap-4"
          >
            <div className="w-16 h-16 border border-white/10 flex items-center justify-center">
              <ShieldAlert size={24} className="text-white/20" />
            </div>
            <div className="text-center">
              <h4 className="text-sm font-black uppercase tracking-tight text-white/60">No Target Selected</h4>
              <p className="text-[10px] text-white/30 mt-1 max-w-[200px]">
                Select a high-risk node to trigger the investigative narrative engine.
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
