import ReactECharts from "echarts-for-react";
import "echarts-gl";
import { motion } from "motion/react";
import { Zap, Calendar } from "lucide-react";
import { useState } from "react";

export function TransactionalView() {
  const [timePeriod, setTimePeriod] = useState<"Current Week" | "Previous Week" | "Last Month">("Current Week");
  // Dynamic datasets based on time period
  const datasets = {
    "Current Week": {
      days: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
      data: [
        // Debits (yIndex = 0)
        [0, 0, 1.2], [1, 0, 1.5], [2, 0, 1.1], [3, 0, 2.1], [4, 0, 1.8], [5, 0, 0.8], [6, 0, 0.5],
        // Credits (yIndex = 1)
        [0, 1, 1.4], [1, 1, 1.6], [2, 1, 1.0], [3, 1, 2.5], [4, 1, 1.7], [5, 1, 0.6], [6, 1, 0.4]
      ],
      debitTotal: "$9.0M",
      creditTotal: "$9.2M",
      title: "Weekly"
    },
    "Previous Week": {
      days: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
      data: [
        [0, 0, 1.8], [1, 0, 2.0], [2, 0, 1.5], [3, 0, 1.1], [4, 0, 1.4], [5, 0, 1.0], [6, 0, 0.9],
        [0, 1, 1.5], [1, 1, 2.2], [2, 1, 1.2], [3, 1, 1.5], [4, 1, 1.1], [5, 1, 0.8], [6, 1, 0.5]
      ],
      debitTotal: "$9.7M",
      creditTotal: "$8.8M",
      title: "Weekly"
    },
    "Last Month": {
      days: ["Wk 1", "Wk 2", "Wk 3", "Wk 4"],
      data: [
        [0, 0, 8.5], [1, 0, 9.2], [2, 0, 7.8], [3, 0, 10.1],
        [0, 1, 9.0], [1, 1, 8.8], [2, 1, 8.5], [3, 1, 11.2]
      ],
      debitTotal: "$35.6M",
      creditTotal: "$37.5M",
      title: "Monthly"
    }
  };

  const currentDataset = datasets[timePeriod];

  // Map the raw data to the format ECharts 3D expects
  const graphData = currentDataset.data.map((item) => ({
    value: [item[0], item[1], item[2]],
    itemStyle: {
      color: item[1] === 0 ? "#ff4d4f" : "#00FF66" // Red for Debits, Green for Credits
    }
  }));

  // Generate dynamic data for weekly cases
  const weeks = ["Wk1", "Wk2", "Wk3", "Wk4", "Wk5", "Wk6"];
  const solvedCases = [45, 52, 38, 65, 48, Math.floor(Math.random() * 20 + 40)];
  const pendingCases = [12, 8, 15, 5, 20, Math.floor(Math.random() * 10 + 10)];

  const weeklyCasesOption = {
    tooltip: {
      trigger: "axis",
      backgroundColor: "#111",
      borderColor: "#00FF66",
      textStyle: { color: "#fff", fontFamily: "monospace" }
    },
    legend: {
      data: ["Solved", "Pending"],
      textStyle: { color: "rgba(255,255,255,0.6)", fontFamily: "monospace" },
      bottom: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: "category",
      boundaryGap: false,
      data: weeks,
      axisLabel: { textStyle: { color: "rgba(255,255,255,0.6)", fontFamily: "monospace" } }
    },
    yAxis: {
      type: "value",
      axisLabel: { textStyle: { color: "rgba(255,255,255,0.6)", fontFamily: "monospace" } },
      splitLine: { lineStyle: { color: "rgba(255,255,255,0.1)" } }
    },
    series: [
      {
        name: "Solved",
        type: "line",
        areaStyle: { color: "rgba(0, 255, 102, 0.2)" },
        lineStyle: { color: "#00FF66" },
        itemStyle: { color: "#00FF66" },
        data: solvedCases
      },
      {
        name: "Pending",
        type: "line",
        areaStyle: { color: "rgba(255, 77, 79, 0.2)" },
        lineStyle: { color: "#ff4d4f" },
        itemStyle: { color: "#ff4d4f" },
        data: pendingCases
      }
    ]
  };

  const option = {
    tooltip: {
      backgroundColor: "#111",
      borderColor: "#00FF66",
      textStyle: { color: "#fff", fontFamily: "monospace" },
      formatter: (params: any) => {
        const typeName = ["Debits", "Credits"][params.value[1]];
        const dayName = currentDataset.days[params.value[0]];
        const value = params.value[2];
        return `${dayName} ${typeName}: $${(value * 1000000).toLocaleString()}`;
      }
    },
    visualMap: {
      show: false,
      min: 0,
      max: timePeriod === "Last Month" ? 15 : 3,
      inRange: {
        color: ["#111111", "#00FF66", "#ff4d4f"]
      }
    },
    xAxis3D: {
      type: "category",
      data: currentDataset.days,
      name: timePeriod === "Last Month" ? "Week" : "Day",
      nameTextStyle: { color: "rgba(255,255,255,0.4)" },
      axisLabel: { textStyle: { color: "rgba(255,255,255,0.6)", fontFamily: "monospace" } },
      axisLine: { lineStyle: { color: "rgba(255,255,255,0.2)" } }
    },
    yAxis3D: {
      type: "category",
      data: ["Debits", "Credits"],
      name: "Type",
      nameTextStyle: { color: "rgba(255,255,255,0.4)" },
      axisLabel: { textStyle: { color: "rgba(255,255,255,0.6)", fontFamily: "monospace" } },
      axisLine: { lineStyle: { color: "rgba(255,255,255,0.2)" } }
    },
    zAxis3D: {
      type: "value",
      name: "Volume (M)",
      nameTextStyle: { color: "rgba(255,255,255,0.4)" },
      axisLabel: { textStyle: { color: "rgba(255,255,255,0.6)", fontFamily: "monospace" } },
      axisLine: { lineStyle: { color: "rgba(255,255,255,0.2)" } }
    },
    grid3D: {
      boxWidth: 200,
      boxDepth: 80,
      viewControl: {
        alpha: 20,
        beta: 40,
        autoRotate: true,
        autoRotateSpeed: 5,
        distance: 250
      },
      light: {
        main: {
          intensity: 1.2,
          shadow: true
        },
        ambient: {
          intensity: 0.3
        }
      },
      environment: "#050505"
    },
    series: [{
      type: "bar3D",
      data: graphData,
      shading: "lambert",
      label: {
        textStyle: {
          fontSize: 12,
          borderWidth: 1
        }
      },
      emphasis: {
        label: {
          textStyle: {
            fontSize: 16,
            color: "#fff"
          }
        },
        itemStyle: {
          color: "#fff"
        }
      }
    }]
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="bg-surface border border-border p-6 min-h-[600px] flex flex-col"
    >
      <div className="flex items-center justify-between mb-8">
        <div>
          <h2 className="text-2xl font-black uppercase tracking-widest text-white">Transactional Mode</h2>
          <span className="label-micro block mt-2 opacity-60">Flow Topography // Dynamics</span>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 bg-surface border border-border px-3 py-2">
            <Calendar size={14} className="text-white/40" />
            <select
              value={timePeriod}
              onChange={(e) => setTimePeriod(e.target.value as any)}
              className="bg-transparent text-xs text-white outline-none font-mono font-bold cursor-pointer"
            >
              <option value="Current Week" className="bg-bg text-white">Current Week</option>
              <option value="Previous Week" className="bg-bg text-white">Previous Week</option>
              <option value="Last Month" className="bg-bg text-white">Last Month</option>
            </select>
          </div>
          <div className="flex items-center gap-2 bg-accent/10 px-4 py-2 border border-accent/20">
            <Zap size={14} className="text-accent" />
            <span className="text-xs font-mono text-accent font-bold">LIVE METRICS</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 flex-1">
        {/* 3D Flow Graph */}
        <div className="flex flex-col gap-4">
          <span className="label-micro text-white/50">Daily Flow Topography // 3D Render</span>
          <div className="w-full h-[400px] rounded-sm overflow-hidden border border-white/5 relative bg-[#050505]">
            <ReactECharts
              option={option}
              style={{ height: "100%", width: "100%", position: "absolute", top: 0, left: 0 }}
              opts={{ renderer: "canvas" }}
            />
          </div>
        </div>

        {/* Weekly Cases Graph */}
        <div className="flex flex-col gap-4">
          <span className="label-micro text-white/50">Weekly Case Resolution // Dynamics</span>
          <div className="w-full h-[400px] rounded-sm border border-white/5 bg-[#050505] p-4">
            <ReactECharts
              option={weeklyCasesOption}
              style={{ height: "100%", width: "100%" }}
            />
          </div>
        </div>
      </div>
      
      <div className="mt-8 grid grid-cols-2 gap-4">
        <div className="p-4 border-l-2 border-danger bg-danger/5">
          <div className="label-micro text-danger">{currentDataset.title} Debits</div>
          <motion.div 
            key={currentDataset.debitTotal} 
            initial={{ opacity: 0, y: -10 }} 
            animate={{ opacity: 1, y: 0 }} 
            className="text-xl font-mono mt-1"
          >
            {currentDataset.debitTotal}
          </motion.div>
        </div>
        <div className="p-4 border-l-2 border-accent bg-accent/5">
          <div className="label-micro text-accent">{currentDataset.title} Credits</div>
          <motion.div 
            key={currentDataset.creditTotal} 
            initial={{ opacity: 0, y: -10 }} 
            animate={{ opacity: 1, y: 0 }} 
            className="text-xl font-mono mt-1"
          >
            {currentDataset.creditTotal}
          </motion.div>
        </div>
      </div>
    </motion.div>
  );
}
