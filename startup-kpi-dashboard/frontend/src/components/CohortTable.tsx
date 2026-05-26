"use client";
import { Card, CardContent } from "@/components/ui/card";

interface CohortTableProps {
  data: {
    matrix: { cohort_month: string; cohort_size: number; retention: number[] }[];
    max_months: number;
    stats: any;
  };
}

export default function CohortTable({ data }: CohortTableProps) {
  if (!data?.matrix?.length) return <p className="text-slate-500">No cohort data available.</p>;

  const getColor = (value: number) => {
    if (value >= 80) return "bg-emerald-500 text-white";
    if (value >= 60) return "bg-emerald-300 text-slate-900";
    if (value >= 40) return "bg-yellow-300 text-slate-900";
    if (value >= 20) return "bg-orange-300 text-slate-900";
    return "bg-red-400 text-white";
  };

  return (
    <Card>
      <CardContent className="p-4 overflow-x-auto">
        <h3 className="text-sm font-semibold text-slate-700 mb-4">Cohort Retention Heatmap</h3>
        <table className="w-full text-sm">
          <thead>
            <tr>
              <th className="text-left p-2 text-slate-600">Cohort</th>
              <th className="p-2 text-slate-600">Size</th>
              {Array.from({ length: data.max_months }, (_, i) => (
                <th key={i} className="p-2 text-slate-600">M{i}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.matrix.map((row) => (
              <tr key={row.cohort_month}>
                <td className="p-2 font-medium text-slate-700">{row.cohort_month}</td>
                <td className="p-2 text-center text-slate-600">{row.cohort_size}</td>
                {row.retention.map((val, i) => (
                  <td key={i} className={`p-2 text-center text-xs font-medium rounded ${getColor(val)}`}>
                    {val.toFixed(0)}%
                  </td>
                ))}
                {Array.from({ length: data.max_months - row.retention.length }, (_, i) => (
                  <td key={`empty-${i}`} className="p-2 text-center text-slate-300">—</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        {data.stats && (
          <div className="mt-4 grid grid-cols-4 gap-4 text-sm">
            <div className="text-center"><span className="text-slate-500 block">Avg M1</span><span className="font-semibold">{data.stats.avg_retention_m1 ?? "—"}%</span></div>
            <div className="text-center"><span className="text-slate-500 block">Avg M3</span><span className="font-semibold">{data.stats.avg_retention_m3 ?? "—"}%</span></div>
            <div className="text-center"><span className="text-slate-500 block">Best Cohort</span><span className="font-semibold">{data.stats.best_cohort ?? "—"}</span></div>
            <div className="text-center"><span className="text-slate-500 block">Worst Cohort</span><span className="font-semibold">{data.stats.worst_cohort ?? "—"}</span></div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
