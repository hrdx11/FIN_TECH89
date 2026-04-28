import { motion } from "motion/react";
import React, { useEffect, useState, useRef } from "react";
import { AlertTriangle, Network } from "lucide-react";
import type { DashboardNode, DashboardLink } from "../../lib/types";

interface VisualizerProps {
  nodes: DashboardNode[];
  links: DashboardLink[];
  activeNodeId?: string;
  onSelectNode?: (node: DashboardNode) => void;
}

export function Visualizer({ nodes, links, activeNodeId, onSelectNode }: VisualizerProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const [vizNodes, setVizNodes] = useState<{ x: number; y: number; id: number }[]>([]);

  useEffect(() => {
    const newNodes = Array.from({ length: Math.max(nodes.length * 2, 20) }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 100,
    }));
    setVizNodes(newNodes);
  }, [nodes.length]);

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!containerRef.current) return;
    const rect = containerRef.current.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width - 0.5) * 20;
    const y = ((e.clientY - rect.top) / rect.height - 0.5) * 20;
    setMousePos({ x, y });
  };

  const handleMouseLeave = () => {
    setMousePos({ x: 0, y: 0 });
  };

  const highRiskNodes = nodes.filter(n => n.risk_score >= 0.85);
  const activeNode = nodes.find(n => n.id === activeNodeId);

  return (
    <div
      ref={containerRef}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      className="relative w-full aspect-video bg-surface border border-white/10 overflow-hidden flex items-center justify-center cursor-crosshair group"
    >
      {/* Top label */}
      <div className="absolute top-4 left-4 flex items-center gap-2 z-20">
        <div className="w-2 h-2 bg-accent animate-pulse" />
        <span className="text-[10px] uppercase font-bold tracking-widest text-white/40 group-hover:text-accent transition-colors">
          Network Topology · {nodes.length} nodes · {links.length} edges
        </span>
      </div>

      {/* Central rotating core */}
      <motion.div
        animate={{
          rotateX: -mousePos.y,
          rotateY: mousePos.x,
          translateZ: 50,
        }}
        className="relative w-64 h-64 flex items-center justify-center [perspective:1000px] [transform-style:preserve-3d]"
      >
        {/* Outer glow */}
        <motion.div
          animate={{
            scale: [1, 1.15, 1],
            opacity: [0.2, 0.4, 0.2],
          }}
          transition={{ repeat: Infinity, duration: 4 }}
          className="absolute inset-0 bg-accent/20 blur-[80px] pointer-events-none"
        />

        {/* Central core */}
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ repeat: Infinity, duration: 30, ease: "linear" }}
          className="relative z-10 w-44 h-44 border-2 border-accent/20 flex items-center justify-center"
        >
          <div className="w-32 h-32 bg-accent/90 flex items-center justify-center relative overflow-hidden group-hover:bg-accent transition-colors">
            <div className="absolute inset-0 bg-gradient-to-tr from-black/60 to-transparent" />

            {/* Recursive squares */}
            <motion.div
              animate={{ rotate: -360 }}
              transition={{ repeat: Infinity, duration: 15, ease: "linear" }}
              className="w-24 h-24 border border-white/30"
            />
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ repeat: Infinity, duration: 10, ease: "linear" }}
              className="absolute w-16 h-16 border border-white/20"
            />

            {/* Node count in center */}
            <div className="absolute inset-0 flex items-center justify-center">
              <Network className="text-black/60" size={28} />
            </div>
          </div>
        </motion.div>

        {/* Floating animated dots */}
        <svg className="absolute inset-0 w-full h-full pointer-events-none opacity-50 z-20">
          {vizNodes.map((node) => (
            <motion.circle
              key={node.id}
              r={node.id < highRiskNodes.length ? 3 : 1.5}
              fill={node.id < highRiskNodes.length ? "#ff4d4f" : "#05e083"}
              animate={{
                cx: [`${node.x}%`, `${node.x + 2}%`, `${node.x}%`],
                cy: [`${node.y}%`, `${node.y - 2}%`, `${node.y}%`],
              }}
              transition={{
                duration: 3 + Math.random() * 2,
                repeat: Infinity,
                ease: "easeInOut",
              }}
            />
          ))}
        </svg>
      </motion.div>

      {/* Bottom alert bar */}
      <div className="absolute bottom-6 left-6 right-6 p-4 border-l-2 border-accent bg-black/40 backdrop-blur-sm z-30 pointer-events-none">
        <h4 className="text-[10px] uppercase font-bold text-accent mb-1 flex items-center gap-2">
          <AlertTriangle size={10} />
          {activeNode ? `Inspecting: ${activeNode.label}` : "Network Analysis"}
        </h4>
        <p className="text-xs text-white/80 leading-tight">
          {activeNode ? (
            <>
              Entity type: <span className="text-accent font-bold">{activeNode.entity_type}</span> ·
              Risk: <span className={activeNode.risk_score >= 0.85 ? "text-danger font-bold" : "text-accent font-bold"}>
                {Math.round(activeNode.risk_score * 100)}%
              </span>
            </>
          ) : (
            <>
              <span className="text-accent font-bold">{highRiskNodes.length} high-risk entities</span> detected
              across {links.length} relationship edges. Click nodes to investigate.
            </>
          )}
        </p>
      </div>

      {/* Top-right node selector */}
      <div className="absolute top-4 right-4 flex flex-col gap-1 z-30 max-h-[200px] overflow-y-auto">
        {highRiskNodes.slice(0, 5).map((node) => (
          <button
            key={node.id}
            onClick={() => onSelectNode?.(node)}
            className={`px-3 py-2 text-left bg-surface/80 backdrop-blur border text-[10px] font-mono transition-all ${
              activeNodeId === node.id
                ? "border-accent text-accent"
                : "border-white/10 text-white/60 hover:border-accent hover:text-accent"
            }`}
          >
            <div className="font-bold">{node.label}</div>
            <div className="text-danger">{Math.round(node.risk_score * 100)}%</div>
          </button>
        ))}
      </div>
    </div>
  );
}
