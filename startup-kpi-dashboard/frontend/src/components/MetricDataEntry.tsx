"use client";
import { useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import api from "@/lib/api";

interface MetricDataEntryProps {
  onSaved: () => void;
  previousMonth?: any;
}

export default function MetricDataEntry({ onSaved, previousMonth }: MetricDataEntryProps) {
  const now = new Date();
  const [form, setForm] = useState({
    month: now.getMonth() + 1,
    year: now.getFullYear(),
    mrr: "",
    new_customers: "",
    churned_customers: "",
    total_customers: "",
    cac_spend: "",
    operating_expenses: "",
    revenue_non_recurring: "",
    cash_in_bank: "",
    new_arr_added: "",
    notes: "",
  });
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const handleChange = (field: string, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async () => {
    setError(null);
    setSaving(true);
    try {
      await api.post("/metrics", {
        ...form,
        mrr: parseFloat(form.mrr) || 0,
        new_customers: parseInt(form.new_customers) || 0,
        churned_customers: parseInt(form.churned_customers) || 0,
        total_customers: parseInt(form.total_customers) || 0,
        cac_spend: parseFloat(form.cac_spend) || 0,
        operating_expenses: parseFloat(form.operating_expenses) || 0,
        revenue_non_recurring: form.revenue_non_recurring ? parseFloat(form.revenue_non_recurring) : null,
        cash_in_bank: form.cash_in_bank ? parseFloat(form.cash_in_bank) : null,
        new_arr_added: form.new_arr_added ? parseFloat(form.new_arr_added) : null,
        notes: form.notes || null,
      });
      onSaved();
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to save");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <Label>Month</Label>
          <select value={form.month} onChange={(e) => handleChange("month", e.target.value)} className="w-full mt-1 border rounded-md p-2 text-sm">
            {Array.from({ length: 12 }, (_, i) => (<option key={i + 1} value={i + 1}>{new Date(2000, i).toLocaleString("default", { month: "long" })}</option>))}
          </select>
        </div>
        <div>
          <Label>Year</Label>
          <Input type="number" value={form.year} onChange={(e) => handleChange("year", e.target.value)} />
        </div>
      </div>

      <Card>
        <CardContent className="p-4 space-y-4">
          <h4 className="font-semibold text-slate-700 text-sm">Revenue</h4>
          <div className="grid grid-cols-3 gap-4">
            <div><Label>MRR ($) *</Label><Input type="number" value={form.mrr} onChange={(e) => handleChange("mrr", e.target.value)} placeholder={previousMonth?.mrr ? `Prev: $${previousMonth.mrr}` : "0"} /></div>
            <div><Label>New ARR Added ($)</Label><Input type="number" value={form.new_arr_added} onChange={(e) => handleChange("new_arr_added", e.target.value)} /></div>
            <div><Label>Non-Recurring Revenue ($)</Label><Input type="number" value={form.revenue_non_recurring} onChange={(e) => handleChange("revenue_non_recurring", e.target.value)} /></div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-4 space-y-4">
          <h4 className="font-semibold text-slate-700 text-sm">Customers</h4>
          <div className="grid grid-cols-3 gap-4">
            <div><Label>New Customers *</Label><Input type="number" value={form.new_customers} onChange={(e) => handleChange("new_customers", e.target.value)} placeholder={previousMonth?.new_customers?.toString() || "0"} /></div>
            <div><Label>Churned Customers *</Label><Input type="number" value={form.churned_customers} onChange={(e) => handleChange("churned_customers", e.target.value)} /></div>
            <div><Label>Total Customers *</Label><Input type="number" value={form.total_customers} onChange={(e) => handleChange("total_customers", e.target.value)} placeholder={previousMonth?.total_customers?.toString() || "0"} /></div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-4 space-y-4">
          <h4 className="font-semibold text-slate-700 text-sm">Spend & Cash</h4>
          <div className="grid grid-cols-3 gap-4">
            <div><Label>Marketing + Sales Spend ($) *</Label><Input type="number" value={form.cac_spend} onChange={(e) => handleChange("cac_spend", e.target.value)} /></div>
            <div><Label>Operating Expenses ($) *</Label><Input type="number" value={form.operating_expenses} onChange={(e) => handleChange("operating_expenses", e.target.value)} /></div>
            <div><Label>Cash in Bank ($)</Label><Input type="number" value={form.cash_in_bank} onChange={(e) => handleChange("cash_in_bank", e.target.value)} /></div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-4 space-y-4">
          <h4 className="font-semibold text-slate-700 text-sm">Notes</h4>
          <Textarea value={form.notes} onChange={(e) => handleChange("notes", e.target.value)} placeholder="Key wins/losses this month..." rows={3} />
        </CardContent>
      </Card>

      {error && <p className="text-red-500 text-sm">{error}</p>}
      <Button onClick={handleSubmit} disabled={saving} className="w-full bg-emerald-600 hover:bg-emerald-700">
        {saving ? "Saving..." : "Save Monthly Data"}
      </Button>
    </div>
  );
}
