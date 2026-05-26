"use client";
import { useState } from "react";
import { useMetrics } from "@/hooks/useMetrics";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import MRRChart from "@/components/MRRChart";
import GrowthRateChart from "@/components/GrowthRateChart";
import ChurnChart from "@/components/ChurnChart";
import CACLTVChart from "@/components/CACLTVChart";
import BurnRateChart from "@/components/BurnRateChart";

export default function MetricsPage() {
  const { trends, loading } = useMetrics();

  if (loading) return <div className="flex items-center justify-center h-64"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-emerald-600" /></div>;

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-800 mb-6">Metrics Deep Dive</h1>
      <Tabs defaultValue="revenue">
        <TabsList className="mb-6">
          <TabsTrigger value="revenue">Revenue</TabsTrigger>
          <TabsTrigger value="customers">Customers</TabsTrigger>
          <TabsTrigger value="efficiency">Efficiency</TabsTrigger>
          <TabsTrigger value="cash">Cash</TabsTrigger>
        </TabsList>
        <TabsContent value="revenue" className="space-y-6">
          <MRRChart data={trends?.mrr_data || []} />
          <GrowthRateChart data={trends?.growth_data || []} />
        </TabsContent>
        <TabsContent value="customers" className="space-y-6">
          <ChurnChart data={trends?.churn_data || []} />
        </TabsContent>
        <TabsContent value="efficiency" className="space-y-6">
          <CACLTVChart data={trends?.cac_ltv_data || []} />
        </TabsContent>
        <TabsContent value="cash" className="space-y-6">
          <BurnRateChart data={trends?.burn_data || []} />
        </TabsContent>
      </Tabs>
    </div>
  );
}
