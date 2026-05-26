"use client";
import { useState, useEffect } from "react";
import MetricDataEntry from "@/components/MetricDataEntry";
import api from "@/lib/api";

export default function InputPage() {
  const [metrics, setMetrics] = useState<any[]>([]);
  const [saved, setSaved] = useState(false);

  const fetchMetrics = async () => {
    try {
      const res = await api.get("/metrics");
      setMetrics(res.data);
    } catch {
      setMetrics([]);
    }
  };

  useEffect(() => { fetchMetrics(); }, []);

  const previousMonth = metrics.length > 0 ? metrics[metrics.length - 1] : undefined;

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">Monthly Data Entry</h1>
      {saved && (
        <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-4 mb-6 text-emerald-700 text-sm">
          Data saved successfully! Your KPIs have been updated.
        </div>
      )}
      <MetricDataEntry
        previousMonth={previousMonth}
        onSaved={() => {
          setSaved(true);
          fetchMetrics();
          setTimeout(() => setSaved(false), 3000);
        }}
      />
    </div>
  );
}
