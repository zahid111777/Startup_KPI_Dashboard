"use client";
import { Card, CardContent } from "@/components/ui/card";
import { Clock, AlertTriangle } from "lucide-react";

interface RunwayCountdownProps {
  months: number | null;
  isInfinite?: boolean;
}

export default function RunwayCountdown({ months, isInfinite }: RunwayCountdownProps) {
  let color = "bg-emerald-500";
  let textColor = "text-emerald-700";
  let bgColor = "bg-emerald-50";
  let label = "Safe";

  if (isInfinite) {
    label = "Cash Flow Positive";
  } else if (months === null) {
    color = "bg-slate-400";
    textColor = "text-slate-600";
    bgColor = "bg-slate-50";
    label = "No Data";
  } else if (months < 6) {
    color = "bg-red-500";
    textColor = "text-red-700";
    bgColor = "bg-red-50";
    label = "Critical";
  } else if (months < 12) {
    color = "bg-yellow-500";
    textColor = "text-yellow-700";
    bgColor = "bg-yellow-50";
    label = "Warning";
  }

  return (
    <Card className={`${bgColor} border-none`}>
      <CardContent className="p-6">
        <div className="flex items-center gap-3 mb-3">
          {months !== null && !isInfinite && months < 12 ? (
            <AlertTriangle className={`h-5 w-5 ${textColor}`} />
          ) : (
            <Clock className={`h-5 w-5 ${textColor}`} />
          )}
          <span className={`text-sm font-medium ${textColor}`}>{label}</span>
        </div>
        <div className="text-3xl font-bold text-slate-900">
          {isInfinite ? "∞" : months !== null ? `${months.toFixed(1)}` : "—"}
        </div>
        <p className="text-sm text-slate-500 mt-1">months runway remaining</p>
        <div className="mt-3 h-2 bg-white/50 rounded-full overflow-hidden">
          <div
            className={`h-full ${color} rounded-full transition-all`}
            style={{ width: isInfinite ? "100%" : months !== null ? `${Math.min(100, (months / 24) * 100)}%` : "0%" }}
          />
        </div>
      </CardContent>
    </Card>
  );
}
