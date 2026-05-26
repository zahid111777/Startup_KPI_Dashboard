"use client";
import { useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Slider } from "@/components/ui/slider";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

interface ScenarioBuilderProps {
  defaults: { mrr: number; growthRate: number; churnRate: number; burnRate: number };
  onCalculate: (params: any) => void;
  onSave: (params: any) => void;
}

export default function ScenarioBuilder({ defaults, onCalculate, onSave }: ScenarioBuilderProps) {
  const [name, setName] = useState("My Scenario");
  const [mrr, setMrr] = useState(defaults.mrr || 10000);
  const [growthRate, setGrowthRate] = useState(defaults.growthRate || 10);
  const [churnRate, setChurnRate] = useState(defaults.churnRate || 5);
  const [burnRate, setBurnRate] = useState(defaults.burnRate || 20000);

  const params = { name, base_mrr: mrr, growth_rate_monthly: growthRate, churn_rate: churnRate, burn_rate: burnRate, scenario_type: "comparison" };

  const handleChange = (setter: any, value: number) => {
    setter(value);
    const timer = setTimeout(() => onCalculate({ ...params, [setter === setGrowthRate ? "growth_rate_monthly" : setter === setChurnRate ? "churn_rate" : "burn_rate"]: value }), 300);
    return () => clearTimeout(timer);
  };

  return (
    <Card>
      <CardContent className="p-6 space-y-6">
        <h3 className="text-sm font-semibold text-slate-700">Scenario Parameters</h3>
        <div>
          <Label>Scenario Name</Label>
          <Input value={name} onChange={(e) => setName(e.target.value)} className="mt-1" />
        </div>
        <div>
          <Label>Base MRR: ${mrr.toLocaleString()}</Label>
          <Slider value={[mrr]} onValueChange={(v: any) => { setMrr(Array.isArray(v) ? v[0] : v); }} min={0} max={100000} step={500} className="mt-2" />
        </div>
        <div>
          <Label>Monthly Growth Rate: {growthRate}%</Label>
          <Slider value={[growthRate]} onValueChange={(v: any) => handleChange(setGrowthRate, Array.isArray(v) ? v[0] : v)} min={-20} max={50} step={0.5} className="mt-2" />
        </div>
        <div>
          <Label>Monthly Churn Rate: {churnRate}%</Label>
          <Slider value={[churnRate]} onValueChange={(v: any) => handleChange(setChurnRate, Array.isArray(v) ? v[0] : v)} min={0} max={30} step={0.5} className="mt-2" />
        </div>
        <div>
          <Label>Monthly Burn Rate: ${burnRate.toLocaleString()}</Label>
          <Slider value={[burnRate]} onValueChange={(v: any) => handleChange(setBurnRate, Array.isArray(v) ? v[0] : v)} min={0} max={200000} step={1000} className="mt-2" />
        </div>
        <Button onClick={() => onSave(params)} className="w-full bg-emerald-600 hover:bg-emerald-700">Save Scenario</Button>
      </CardContent>
    </Card>
  );
}
