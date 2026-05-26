"use client";
import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Users, Activity, Database } from "lucide-react";
import RoleGuard from "@/components/RoleGuard";
import api from "@/lib/api";

export default function AdminPage() {
  const [stats, setStats] = useState<any>(null);

  useEffect(() => {
    api.get("/admin/stats").then((r) => setStats(r.data)).catch(() => {});
  }, []);

  return (
    <RoleGuard requiredRole="admin">
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-slate-800">Admin Dashboard</h1>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card>
            <CardHeader className="pb-2"><CardTitle className="text-sm text-slate-500 flex items-center gap-2"><Users className="h-4 w-4" />Total Users</CardTitle></CardHeader>
            <CardContent><span className="text-3xl font-bold">{stats?.total_users ?? "—"}</span></CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2"><CardTitle className="text-sm text-slate-500 flex items-center gap-2"><Activity className="h-4 w-4" />Active Users (7d)</CardTitle></CardHeader>
            <CardContent><span className="text-3xl font-bold">{stats?.active_users_7d ?? "—"}</span></CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2"><CardTitle className="text-sm text-slate-500 flex items-center gap-2"><Database className="h-4 w-4" />Total Metrics</CardTitle></CardHeader>
            <CardContent><span className="text-3xl font-bold">{stats?.total_metrics ?? "—"}</span></CardContent>
          </Card>
        </div>
      </div>
    </RoleGuard>
  );
}
