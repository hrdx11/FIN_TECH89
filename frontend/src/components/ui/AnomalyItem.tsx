import { motion } from "motion/react";
import { cn } from "../../lib/utils";
import type { AlertSummary } from "../../lib/types";

interface AnomalyItemProps {
  alert: AlertSummary;
  index: number;
  onSelect?: (alertId: string) => void;
}

export function AnomalyItem({ alert, index, onSelect }: AnomalyItemProps) {
  const isHighRisk = alert.risk_score >= 0.85;

  return (
    <motion.div
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.1 }}
      onClick={() => onSelect?.(alert.id)}
      className="group flex justify-between items-center p-6 border-b border-border hover:bg-white/5 cursor-pointer transition-all"
    >
      <div className="flex flex-col gap-1">
        <span className="font-mono text-[10px] text-accent">
          {alert.updated_at ? new Date(alert.updated_at).toLocaleTimeString() : "—"}
        </span>
        <h3 className="text-sm font-black uppercase tracking-tight group-hover:text-accent transition-colors">
          {alert.scenario.replace(/_/g, " ")}
        </h3>
        <span className="label-micro font-mono opacity-40">
          {alert.source_account_id} → {alert.destination_account_id}
        </span>
      </div>

      <div
        className={cn(
          "px-3 py-1 font-mono text-xs font-bold border-l-2",
          isHighRisk ? "border-accent text-accent" : "border-white/20 text-white/40"
        )}
      >
        {Math.round(alert.risk_score * 100)}%
      </div>
    </motion.div>
  );
}
