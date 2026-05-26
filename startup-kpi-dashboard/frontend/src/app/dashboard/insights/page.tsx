"use client";
import { useState } from "react";
import InsightCard from "@/components/InsightCard";
import StartupQAChat from "@/components/StartupQAChat";
import { Button } from "@/components/ui/button";
import api from "@/lib/api";

export default function InsightsPage() {
  const [healthCheck, setHealthCheck] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const generateHealthCheck = async () => {
    setLoading(true);
    try {
      const res = await api.post("/insights/health-check");
      setHealthCheck(res.data);
    } catch {
      setHealthCheck({ content: "Unable to generate. Check your LLM configuration.", provider: "none" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-800">AI Insights</h1>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <Button onClick={generateHealthCheck} disabled={loading} className="bg-emerald-600 hover:bg-emerald-700">
            {loading ? "Generating..." : "Generate Health Check"}
          </Button>
          {healthCheck && <InsightCard title="Monthly Health Check" content={healthCheck.content} provider={healthCheck.provider} />}
        </div>
        <StartupQAChat />
      </div>
    </div>
  );
}
