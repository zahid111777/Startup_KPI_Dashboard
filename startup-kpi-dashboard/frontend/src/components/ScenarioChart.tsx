"use client";
import { Card, CardContent } from "@/components/ui/card";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";

interface ScenarioChartProps {
  scenarios: {
    optimistic: { mrr_projection: number[] };
    realistic: { mrr_projection: number[] };
    pessimistic: { mrr_projection: number[] };
  } | null;
}

export default function ScenarioChart({ scenarios }: ScenarioChartProps) {
  if (!scenarios) return null;

  const data = Array.from({ length: 24 }, (_, i) => ({
    month: `M${i + 1}`,
    optimistic: scenarios.optimistic?.mrr_projection?.[i] || 0,
    realistic: scenarios.realistic?.mrr_projection?.[i] || 0,
    pessimistic: scenarios.pessimistic?.mrr_projection?.[i] || 0,
  }));

  return (
    <Card>
      <CardContent className="p-4">
        <h3 className="text-sm font-semibold text-slate-700 mb-4">Scenario Comparison — 24 Month MRR Projection</h3>
        <ResponsiveContainer width="100%" height={350}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis dataKey="month" tick={{ fontSize: 11 }} />
            <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
            <Tooltip formatter={(v: any) => [`$${Number(v).toLocaleString()}`]} />
            <Legend />
            <Line type="monotone" dataKey="optimistic" stroke="#22C55E" strokeWidth={2} name="Optimistic" dot={false} />
            <Line type="monotone" dataKey="realistic" stroke="#3B82F6" strokeWidth={2} name="Realistic" dot={false} />
            <Line type="monotone" dataKey="pessimistic" stroke="#EF4444" strokeWidth={2} name="Pessimistic" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
