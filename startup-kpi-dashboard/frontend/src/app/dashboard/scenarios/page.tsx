"use client";
import { useState, useEffect, useCallback } from "react";
import { useScenarios } from "@/hooks/useScenarios";
import { useMetrics } from "@/hooks/useMetrics";
import ScenarioBuilder from "@/components/ScenarioBuilder";
import ScenarioChart from "@/components/ScenarioChart";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Trash2 } from "lucide-react";
import api from "@/lib/api";

export default function ScenariosPage() {
  const { kpis } = useMetrics();
  const { scenarios, fetchScenarios, createScenario, deleteScenario } = useScenarios();
  const [liveScenarios, setLiveScenarios] = useState<any>(null);

  useEffect(() => { fetchScenarios(); }, [fetchScenarios]);

  const current = kpis?.current;

  const handleCalculate = useCallback(async (params: any) => {
    // Debounced live calculation would happen here
    // For simplicity, we compute on save
  }, []);

  const handleSave = async (params: any) => {
    const result = await createScenario(params);
    if (result?.results) setLiveScenarios(result.results);
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-800">Scenario Builder</h1>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <ScenarioBuilder
          defaults={{
            mrr: current?.mrr || 10000,
            growthRate: current?.mom_growth_rate || 10,
            churnRate: current?.churn_rate || 5,
            burnRate: current?.burn_rate || 20000,
          }}
          onCalculate={handleCalculate}
          onSave={handleSave}
        />
        <div className="lg:col-span-2">
          <ScenarioChart scenarios={liveScenarios || (scenarios[0]?.results)} />
          {scenarios.length > 0 && (
            <div className="mt-4 space-y-3">
              <h3 className="text-sm font-semibold text-slate-700">Saved Scenarios</h3>
              {scenarios.map((s: any) => (
                <Card key={s.id}>
                  <CardContent className="p-3 flex items-center justify-between">
                    <div>
                      <span className="font-medium text-sm">{s.name}</span>
                      <span className="text-xs text-slate-500 ml-3">
                        Break-even: M{s.results?.realistic?.breakeven_month || "N/A"} | Cash-out: M{s.results?.realistic?.cashout_month || "N/A"}
                      </span>
                    </div>
                    <Button variant="ghost" size="icon" onClick={() => deleteScenario(s.id)}>
                      <Trash2 className="h-4 w-4 text-red-400" />
                    </Button>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
