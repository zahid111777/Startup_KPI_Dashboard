"use client";
import { useState, useEffect } from "react";
import CohortTable from "@/components/CohortTable";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import api from "@/lib/api";

export default function CohortsPage() {
  const [cohortData, setCohortData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [cohortMonth, setCohortMonth] = useState("2026-01");
  const [cohortSize, setCohortSize] = useState(100);
  const [retentionStr, setRetentionStr] = useState("100, 85, 72, 65, 58");
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");

  const fetchCohorts = () => {
    api.get("/cohorts").then((res) => setCohortData(res.data)).catch(() => {}).finally(() => setLoading(false));
  };

  useEffect(fetchCohorts, []);

  const addCohort = async () => {
    setSaving(true);
    setMsg("");
    try {
      const retention = retentionStr.split(",").map((s) => parseFloat(s.trim())).filter((n) => !isNaN(n));
      await api.post("/cohorts", { cohort_month: cohortMonth, cohort_size: cohortSize, retention_by_month: retention });
      setMsg("Cohort added!");
      fetchCohorts();
    } catch { setMsg("Error adding cohort."); }
    finally { setSaving(false); setTimeout(() => setMsg(""), 3000); }
  };

  if (loading) return <div className="flex items-center justify-center h-64"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-emerald-600" /></div>;

  const hasData = cohortData?.matrix?.length > 0;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-800">Cohort Analysis</h1>
      {hasData && <CohortTable data={cohortData} />}
      <Card>
        <CardHeader><CardTitle>Add Cohort</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div><Label>Cohort Month</Label><Input type="month" value={cohortMonth} onChange={(e) => setCohortMonth(e.target.value)} /></div>
            <div><Label>Cohort Size</Label><Input type="number" value={cohortSize} onChange={(e) => setCohortSize(parseInt(e.target.value) || 0)} /></div>
            <div><Label>Retention % (comma-separated)</Label><Input value={retentionStr} onChange={(e) => setRetentionStr(e.target.value)} placeholder="100, 85, 72, 65" /></div>
          </div>
          <Button onClick={addCohort} disabled={saving} className="bg-emerald-600 hover:bg-emerald-700">{saving ? "Saving..." : "Add Cohort"}</Button>
          {msg && <p className="text-sm text-emerald-600">{msg}</p>}
        </CardContent>
      </Card>
      {!hasData && <p className="text-slate-500 text-center">No cohort data yet. Add your first cohort above.</p>}
    </div>
  );
}
