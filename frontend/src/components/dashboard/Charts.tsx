import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip as RechartsTooltip } from "recharts";
import ReactECharts from "echarts-for-react";
import type { ScenarioSummary, TransactionFeedItem } from "../../lib/types";

interface DashboardChartsProps {
  scenarios: ScenarioSummary[];
  transactions: TransactionFeedItem[];
}

export function DashboardCharts({ scenarios, transactions }: DashboardChartsProps) {
  const barData = scenarios.slice(0, 5).map(s => ({
    name: s.scenario.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()).slice(0, 18),
    total: s.transaction_count,
    flagged: s.flagged_count,
  }));

  const timeData = transactions.slice(0, 8).map((t, i) => ({
    time: `T-${i}`,
    risk: Math.round(t.risk_score * 100),
    amount: Math.round(t.amount / 100),
  }));

  const pieData = scenarios.slice(0, 5).map(s => ({
    name: s.scenario.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()).slice(0, 18),
    value: s.transaction_count
  }));

  const echartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: '#111',
      borderColor: '#00FF66',
      textStyle: { color: '#fff', fontFamily: 'monospace', fontSize: 10 }
    },
    grid: { left: '3%', right: '5%', bottom: '5%', top: '5%', containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { color: 'rgba(255,255,255,0.5)', fontFamily: 'monospace' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    yAxis: {
      type: 'category',
      data: pieData.map(d => d.name),
      axisLabel: { color: '#fff', fontFamily: 'monospace', fontSize: 10 },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    series: [
      {
        name: 'Cases',
        type: 'bar',
        data: pieData.map(d => d.value),
        itemStyle: {
          color: function (params: any) {
            const colors = ['#00FF66', '#ff4d4f', '#ffbe55', '#4d4dff', '#00e5ff'];
            return colors[params.dataIndex % colors.length];
          },
          borderRadius: [0, 4, 4, 0]
        },
        label: {
          show: true,
          position: 'right',
          color: '#fff',
          fontFamily: 'monospace',
          fontSize: 10
        },
        realtimeSort: true,
        animationDuration: 1000,
        animationEasing: 'cubicOut'
      }
    ]
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-px bg-border border border-border">
      {/* Scenario Distribution */}
      <div className="bg-surface p-8 flex flex-col gap-6">
        <div className="flex items-center gap-2">
          <span className="label-micro">Scenario Density</span>
        </div>

        <div className="h-64 w-full mt-4">
          <ReactECharts
            option={echartsOption}
            style={{ height: "100%", width: "100%" }}
            opts={{ renderer: "canvas" }}
          />
        </div>
      </div>

      {/* Risk Timeline */}
      <div className="bg-surface p-8 flex flex-col gap-6">
        <div className="flex justify-between items-center">
          <span className="label-micro">Risk Δ Timeline</span>
          <div className="flex gap-4">
            <div className="flex items-center gap-1">
              <div className="w-1 h-1 bg-accent" />
              <span className="label-micro text-[8px]">Risk Score</span>
            </div>
          </div>
        </div>

        <div className="h-48 w-full mt-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={timeData}>
              <XAxis dataKey="time" hide />
              <YAxis hide />
              <RechartsTooltip
                contentStyle={{
                  backgroundColor: '#111111',
                  border: '1px solid rgba(255,255,255,0.1)',
                  borderRadius: 0,
                  fontSize: 10,
                  fontFamily: 'monospace',
                }}
              />
              <Line type="stepAfter" dataKey="risk" stroke="#00FF66" strokeWidth={3} dot={false} />
              <Line type="monotone" dataKey="amount" stroke="#ffbe55" strokeWidth={1} dot={false} strokeDasharray="4 4" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
