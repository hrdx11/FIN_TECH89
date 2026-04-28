import { motion } from "motion/react";
import { cn } from "../../lib/utils";
import type { TransactionFeedItem } from "../../lib/types";

interface TransactionFeedProps {
  transactions: TransactionFeedItem[];
  onSelectTransaction?: (t: TransactionFeedItem) => void;
}

export function TransactionFeed({ transactions, onSelectTransaction }: TransactionFeedProps) {
  return (
    <div className="bg-surface border border-border">
      <div className="p-6 border-b border-border flex justify-between items-center">
        <span className="label-micro">Transaction Feed</span>
        <span className="label-micro text-accent">Live · {transactions.length} Events</span>
      </div>

      <div className="divide-y divide-border max-h-[400px] overflow-y-auto">
        {transactions.map((txn, idx) => {
          const isHighRisk = txn.risk_score >= 0.85;
          return (
            <motion.div
              key={txn.transaction_id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.05 }}
              onClick={() => onSelectTransaction?.(txn)}
              className="group grid grid-cols-[1fr_1.2fr_1fr_0.8fr_0.6fr_0.8fr] gap-4 items-center p-5 hover:bg-white/5 cursor-pointer transition-all"
            >
              {/* ID & Time */}
              <div className="flex flex-col gap-0.5">
                <span className="text-xs font-black uppercase tracking-tight group-hover:text-accent transition-colors">
                  {txn.transaction_id}
                </span>
                <span className="font-mono text-[9px] text-white/30">
                  {new Date(txn.event_ts).toLocaleTimeString()}
                </span>
              </div>

              {/* Scenario */}
              <span className="text-xs text-white/60">
                {txn.scenario.replace(/_/g, " ")}
              </span>

              {/* Accounts */}
              <span className="text-[10px] font-mono text-white/40">
                {txn.source_account_id} → {txn.destination_account_id}
              </span>

              {/* Amount */}
              <span className="text-sm font-bold font-mono text-white">
                {txn.currency} {txn.amount.toLocaleString(undefined, { minimumFractionDigits: 2 })}
              </span>

              {/* Risk */}
              <div
                className={cn(
                  "inline-flex items-center justify-center px-2 py-1 font-mono text-[10px] font-bold border",
                  isHighRisk
                    ? "border-danger text-danger bg-danger/10 risk-pulse"
                    : txn.risk_score >= 0.5
                    ? "border-amber text-amber bg-amber/5"
                    : "border-white/10 text-white/40"
                )}
              >
                {Math.round(txn.risk_score * 100)}%
              </div>

              {/* Payment Rail */}
              <span className="text-[10px] font-mono text-white/30 uppercase">
                {txn.is_cross_border ? "Cross-border" : "Domestic"} · {txn.payment_rail}
              </span>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
