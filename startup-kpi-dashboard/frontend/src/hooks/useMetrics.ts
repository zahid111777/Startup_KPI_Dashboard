"use client";
import { useState, useEffect, useCallback } from "react";
import api from "@/lib/api";

export function useMetrics() {
  const [metrics, setMetrics] = useState<any[]>([]);
  const [kpis, setKpis] = useState<any>(null);
  const [trends, setTrends] = useState<any>(null);
  const [healthScore, setHealthScore] = useState<any>(null);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchAll = useCallback(async () => {
    setLoading(true);
    try {
      const [metricsRes, kpisRes, trendsRes, healthRes, alertsRes] = await Promise.all([
        api.get("/metrics").catch(() => ({ data: [] })),
        api.get("/analytics/kpis").catch(() => ({ data: null })),
        api.get("/analytics/trends").catch(() => ({ data: null })),
        api.get("/analytics/health-score").catch(() => ({ data: { score: 0, status: "No data" } })),
        api.get("/analytics/thresholds").catch(() => ({ data: { alerts: [] } })),
      ]);
      setMetrics(metricsRes.data);
      setKpis(kpisRes.data);
      setTrends(trendsRes.data);
      setHealthScore(healthRes.data);
      setAlerts(alertsRes.data?.alerts || []);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAll();
  }, [fetchAll]);

  return { metrics, kpis, trends, healthScore, alerts, loading, refetch: fetchAll };
}
