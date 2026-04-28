import { motion } from "motion/react";
import { BookOpen, CheckCircle, AlertOctagon, Send, FileCheck, Scale } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { cn } from "../../lib/utils";

export function GuidelinesView() {
  const [feedback, setFeedback] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!feedback.trim()) return;
    
    setIsSubmitting(true);
    // Simulate network request
    setTimeout(() => {
      toast.success("Feedback Transmitted", {
        description: "Your report has been logged to the central command center.",
      });
      setFeedback("");
      setIsSubmitting(false);
    }, 800);
  };

  const guidelines = [
    {
      title: "Mule Ring Identification",
      desc: "Look for high-velocity transactions between newly created accounts. Freeze source accounts immediately if rapid layering is detected.",
      icon: AlertOctagon,
      color: "text-danger",
      border: "border-danger"
    },
    {
      title: "Account Takeover Protocol",
      desc: "If device trust score drops below 20% during a session and is followed by a large outbound transfer, block the associated IP address.",
      icon: AlertOctagon,
      color: "text-amber",
      border: "border-amber"
    },
    {
      title: "Cross-Border Clearance",
      desc: "Transactions over $10k moving cross-border must have valid KYC. If missing, flag for manual review before marking as clear.",
      icon: CheckCircle,
      color: "text-accent",
      border: "border-accent"
    },
    {
      title: "AML Punishments & Escalation",
      desc: "Confirmed Money Laundering events must be immediately reported to FinCEN. Offenders face up to 20 years imprisonment and fines of up to $500,000 or twice the value of the property involved in the transaction.",
      icon: Scale,
      color: "text-white",
      border: "border-white"
    }
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="space-y-8 max-w-4xl mx-auto"
    >
      <div className="flex items-center gap-4 border-b border-border pb-6">
        <div className="w-12 h-12 bg-white/5 border border-white/10 flex items-center justify-center">
          <BookOpen className="text-white" size={24} />
        </div>
        <div>
          <h2 className="text-3xl font-black uppercase tracking-widest text-white">Operational Guidelines</h2>
          <span className="label-micro block mt-2 opacity-60">Standard Operating Procedures // FraudOps Unit</span>
        </div>
      </div>

      <div className="space-y-4">
        {guidelines.map((guide, idx) => (
          <motion.div
            key={idx}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.1 }}
            className={cn("bg-surface border-l-4 p-6 flex gap-6 items-start", guide.border)}
          >
            <guide.icon className={cn("mt-1 shrink-0", guide.color)} size={20} />
            <div>
              <h3 className="text-sm font-bold uppercase tracking-wider text-white mb-2">{guide.title}</h3>
              <p className="text-sm text-white/60 leading-relaxed font-mono">{guide.desc}</p>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="bg-surface border border-border p-8 mt-12">
        <div className="flex items-center gap-3 mb-6">
          <FileCheck className="text-accent" size={20} />
          <h3 className="text-lg font-bold uppercase tracking-widest text-white">System Feedback</h3>
        </div>
        <p className="text-sm text-white/50 mb-6 font-mono">
          Report false positives, suggest rule tuning, or request new dashboard features.
        </p>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <textarea
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            placeholder="ENTER FEEDBACK HERE..."
            className="w-full h-32 bg-black border border-white/10 p-4 text-sm font-mono text-white placeholder:text-white/20 focus:outline-none focus:border-accent transition-colors resize-none"
            required
          />
          <button
            type="submit"
            disabled={isSubmitting}
            className="flex items-center gap-2 px-6 py-3 bg-accent text-bg font-bold text-sm uppercase tracking-widest hover:bg-white transition-colors disabled:opacity-50"
          >
            {isSubmitting ? (
              <span className="animate-pulse">Transmitting...</span>
            ) : (
              <>
                <Send size={16} /> Submit Report
              </>
            )}
          </button>
        </form>
      </div>
    </motion.div>
  );
}
