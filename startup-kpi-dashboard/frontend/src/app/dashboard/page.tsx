"use client";
import { useState, useEffect } from "react";
import { useMetrics } from "@/hooks/useMetrics";
import KPICard from "@/components/KPICard";
import RunwayCountdown from "@/components/RunwayCountdown";
import HealthScoreGauge from "@/components/HealthScoreGauge";
import WarningBanner from "@/components/WarningBanner";
import MRRChart from "@/components/MRRChart";
import BurnRateChart from "@/components/BurnRateChart";
import InsightCard from "@/components/InsightCard";
import { Button } from "@/components/ui/button";
import api from "@/lib/api";
import Link from "next/link";

export default function DashboardPage() {
  const { kpis, trends, healthScore, alerts, loading } = useMetrics();
  const [insight, setInsight] = useState<any>(null);

  const current = kpis?.current;

  const generateHealthCheck = async () => {
    try {
      const res = await api.post("/insights/health-check");
      setInsight(res.data);
    } catch {
      setInsight({ content: "Unable to generate health check. Please check your LLM configuration.", provider: "none" });
    }
  };

  if (loading) return <div className="flex items-center justify-center h-64"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-emerald-600" /></div>;

  if (!current) {
    return (
      <div className="text-center py-20">
        <h2 className="text-2xl font-bold text-slate-800 mb-4">Welcome to Your Dashboard</h2>
        <p className="text-slate-600 mb-6">Add your first month of data to get started.</p>
        <Link href="/dashboard/input"><Button className="bg-emerald-600 hover:bg-emerald-700">Enter Monthly Data</Button></Link>
      </div>
    );
  }

  const fmt = (v: number | undefined | null) => v !== undefined && v !== null ? `$${v.toLocaleString(undefined, { maximumFractionDigits: 0 })}` : "—";
  const pct = (v: number | undefined | null) => v !== undefined && v !== null ? `${v.toFixed(1)}%` : "—";

  return (
    <div className="space-y-6">
      <WarningBanner alerts={alerts} />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <HealthScoreGauge score={healthScore?.score || 0} status={healthScore?.status || "No data"} />
        <RunwayCountdown
          months={current.runway_months >= 9999 ? null : current.runway_months}
          isInfinite={current.burn_rate <= 0 || current.runway_months >= 9999}
        />
        <div className="space-y-3">
          <Button onClick={generateHealthCheck} className="w-full bg-emerald-600 hover:bg-emerald-700">Generate AI Health Check</Button>
          <Link href="/dashboard/report" className="block">
            <Button variant="outline" className="w-full">Generate Investor Update</Button>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4">
        <KPICard title="MRR" value={fmt(current.mrr)} change={current.mom_growth_rate} />
        <KPICard title="ARR" value={fmt(current.arr)} />
        <KPICard title="Churn" value={pct(current.churn_rate)} />
        <KPICard title="CAC" value={current.cac === Infinity ? "∞" : fmt(current.cac)} />
        <KPICard title="LTV" value={fmt(current.ltv)} />
        <KPICard title="LTV:CAC" value={current.ltv_cac_ratio ? `${current.ltv_cac_ratio.toFixed(1)}:1` : "—"} />
        <KPICard title="Burn" value={fmt(current.burn_rate)} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <MRRChart data={trends?.mrr_data || []} />
        <BurnRateChart data={trends?.burn_data || []} />
      </div>

      {insight && <InsightCard title="AI Health Check" content={insight.content} provider={insight.provider} />}
    </div>
  );
}
