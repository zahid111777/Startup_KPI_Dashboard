"use client";
import { AlertTriangle, XCircle, Info } from "lucide-react";

interface Alert {
  severity: string;
  metric: string;
  message: string;
}

export default function WarningBanner({ alerts }: { alerts: Alert[] }) {
  const critical = alerts.filter((a) => a.severity === "CRITICAL");
  if (critical.length === 0) return null;

  return (
    <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
      <div className="flex items-center gap-2 mb-2">
        <XCircle className="h-5 w-5 text-red-500" />
        <span className="font-semibold text-red-700">Critical Alerts</span>
      </div>
      {critical.map((alert, i) => (
        <p key={i} className="text-sm text-red-600 ml-7">{alert.message}</p>
      ))}
    </div>
  );
}
