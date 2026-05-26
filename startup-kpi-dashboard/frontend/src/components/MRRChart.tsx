"use client";
import { Card, CardContent } from "@/components/ui/card";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function MRRChart({ data }: { data: any[] }) {
  if (!data?.length) return null;
  return (
    <Card>
      <CardContent className="p-4">
        <h3 className="text-sm font-semibold text-slate-700 mb-4">Monthly Recurring Revenue</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis dataKey="period" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
            <Tooltip formatter={(v: any) => [`$${Number(v).toLocaleString()}`, "MRR"]} />
            <Line type="monotone" dataKey="mrr" stroke="#059669" strokeWidth={2} dot={{ fill: "#059669" }} />
          </LineChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
