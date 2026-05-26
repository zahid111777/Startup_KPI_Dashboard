"use client";
import { Card, CardContent } from "@/components/ui/card";
import { CheckCircle, XCircle } from "lucide-react";

interface Provider {
  provider: string;
  available: boolean;
  model: string;
}

export default function ProviderStatus({ providers }: { providers: Provider[] }) {
  return (
    <Card>
      <CardContent className="p-4">
        <h3 className="text-sm font-semibold text-slate-700 mb-3">LLM Provider Status</h3>
        <div className="space-y-2">
          {providers.map((p) => (
            <div key={p.provider} className="flex items-center justify-between p-2 rounded-lg bg-slate-50">
              <div className="flex items-center gap-2">
                {p.available ? <CheckCircle className="h-4 w-4 text-emerald-500" /> : <XCircle className="h-4 w-4 text-red-400" />}
                <span className="text-sm font-medium capitalize">{p.provider}</span>
              </div>
              <span className="text-xs text-slate-500">{p.model}</span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
