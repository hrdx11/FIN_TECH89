import { motion } from "motion/react";
import { cn } from "../../lib/utils";
import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  label: string;
  value: string;
  trend?: string;
  sublabel?: string;
  icon?: LucideIcon;
  variant?: "default" | "active" | "danger";
}

export function StatCard({ label, value, trend, sublabel, icon: Icon, variant = "default" }: StatCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        "bg-surface p-6 border-l-4 transition-all hover:bg-white/5",
        variant === "active" ? "border-accent" : variant === "danger" ? "border-danger" : "border-white/10"
      )}
    >
      <div className="flex justify-between items-start mb-4">
        <span className="label-micro">{label}</span>
        {Icon && <Icon size={14} className={variant === "active" ? "text-accent" : variant === "danger" ? "text-danger" : "text-white/20"} />}
      </div>
      
      <div className="flex items-baseline gap-2">
        <h2 className={cn(
          "text-3xl font-bold tracking-tight font-mono",
          variant === "active" ? "text-accent" : variant === "danger" ? "text-danger" : "text-white"
        )}>
          {value}
        </h2>
        {trend && (
          <span className="text-[10px] font-mono text-accent">
            {trend}
          </span>
        )}
      </div>

      {sublabel && (
        <div className="mt-2 label-micro opacity-60">
          {sublabel}
        </div>
      )}
    </motion.div>
  );
}
