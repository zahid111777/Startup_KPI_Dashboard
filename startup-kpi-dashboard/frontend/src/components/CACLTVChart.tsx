"use client";
import { Card, CardContent } from "@/components/ui/card";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";

export default function CACLTVChart({ data }: { data: any[] }) {
  if (!data?.length) return null;
  return (
    <Card>
      <CardContent className="p-4">
        <h3 className="text-sm font-semibold text-slate-700 mb-4">CAC vs LTV</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis dataKey="period" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `$${v}`} />
            <Tooltip formatter={(v: any) => [`$${Number(v).toLocaleString()}`]} />
            <Legend />
            <Bar dataKey="cac" fill="#EAB308" name="CAC" radius={[4, 4, 0, 0]} />
            <Bar dataKey="ltv" fill="#059669" name="LTV" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
