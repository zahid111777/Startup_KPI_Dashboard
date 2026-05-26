"use client";
import { Card, CardContent } from "@/components/ui/card";
import { Sparkles } from "lucide-react";

export default function InsightCard({ title, content, provider }: { title: string; content: string; provider?: string }) {
  return (
    <Card className="border-emerald-200 bg-emerald-50/50">
      <CardContent className="p-4">
        <div className="flex items-center gap-2 mb-2">
          <Sparkles className="h-4 w-4 text-emerald-600" />
          <span className="text-sm font-semibold text-emerald-700">{title}</span>
          {provider && <span className="text-xs text-slate-400 ml-auto">via {provider}</span>}
        </div>
        <p className="text-sm text-slate-700 whitespace-pre-wrap">{content}</p>
      </CardContent>
    </Card>
  );
}
