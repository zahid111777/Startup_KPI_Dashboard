"use client";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

interface KPICardProps {
  title: string;
  value: string;
  change?: number;
  format?: string;
  subtitle?: string;
}

export default function KPICard({ title, value, change, subtitle }: KPICardProps) {
  const isPositive = change !== undefined && change > 0;
  const isNegative = change !== undefined && change < 0;

  return (
    <Card className="bg-white">
      <CardContent className="p-4">
        <div className="flex justify-between items-start">
          <p className="text-sm text-slate-500">{title}</p>
          {change !== undefined && (
            <span className={`flex items-center text-xs font-medium ${isPositive ? "text-emerald-600" : isNegative ? "text-red-500" : "text-slate-500"}`}>
              {isPositive ? <TrendingUp className="h-3 w-3 mr-1" /> : isNegative ? <TrendingDown className="h-3 w-3 mr-1" /> : <Minus className="h-3 w-3 mr-1" />}
              {Math.abs(change).toFixed(1)}%
            </span>
          )}
        </div>
        <p className="text-2xl font-bold text-slate-900 mt-1">{value}</p>
        {subtitle && <p className="text-xs text-slate-400 mt-1">{subtitle}</p>}
      </CardContent>
    </Card>
  );
}
