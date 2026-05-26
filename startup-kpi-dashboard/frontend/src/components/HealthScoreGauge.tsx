"use client";
import { Card, CardContent } from "@/components/ui/card";

interface HealthScoreGaugeProps {
  score: number;
  status: string;
}

export default function HealthScoreGauge({ score, status }: HealthScoreGaugeProps) {
  let color = "text-emerald-500";
  let bg = "bg-emerald-500";
  if (score < 20) { color = "text-red-500"; bg = "bg-red-500"; }
  else if (score < 40) { color = "text-orange-500"; bg = "bg-orange-500"; }
  else if (score < 60) { color = "text-yellow-500"; bg = "bg-yellow-500"; }
  else if (score < 80) { color = "text-emerald-400"; bg = "bg-emerald-400"; }

  return (
    <Card className="bg-white">
      <CardContent className="p-6 text-center">
        <p className="text-sm text-slate-500 mb-2">Startup Health Score</p>
        <div className="relative inline-flex items-center justify-center">
          <svg className="w-24 h-24 -rotate-90" viewBox="0 0 36 36">
            <path className="text-slate-200" strokeDasharray="100, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="currentColor" strokeWidth="3" />
            <path className={color} strokeDasharray={`${score}, 100`} d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
          </svg>
          <span className={`absolute text-2xl font-bold ${color}`}>{score}</span>
        </div>
        <p className={`text-sm font-medium mt-2 ${color}`}>{status}</p>
      </CardContent>
    </Card>
  );
}
