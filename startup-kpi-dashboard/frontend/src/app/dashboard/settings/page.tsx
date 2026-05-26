"use client";
import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";
import ProviderStatus from "@/components/ProviderStatus";
import ProviderSettings from "@/components/ProviderSettings";
import api from "@/lib/api";

export default function SettingsPage() {
  const [profile, setProfile] = useState({ name: "", industry: "", stage: "", founded_year: 2024 });
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");
  const [providers, setProviders] = useState<any[]>([]);

  useEffect(() => {
    api.get("/settings/profile").then((r) => { if (r.data) setProfile(r.data); }).catch(() => {});
    api.get("/settings/providers").then((r) => setProviders(r.data || [])).catch(() => {});
  }, []);

  const saveProfile = async () => {
    setSaving(true);
    try {
      await api.put("/settings/profile", profile);
      setMsg("Profile saved!");
    } catch { setMsg("Error saving profile."); }
    finally { setSaving(false); setTimeout(() => setMsg(""), 3000); }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-800">Settings</h1>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader><CardTitle>Startup Profile</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div><Label>Company Name</Label><Input value={profile.name} onChange={(e) => setProfile({ ...profile, name: e.target.value })} /></div>
            <div><Label>Industry</Label><Input value={profile.industry} onChange={(e) => setProfile({ ...profile, industry: e.target.value })} /></div>
            <div><Label>Stage</Label><Input value={profile.stage} onChange={(e) => setProfile({ ...profile, stage: e.target.value })} placeholder="seed, series-a, etc." /></div>
            <div><Label>Founded Year</Label><Input type="number" value={profile.founded_year} onChange={(e) => setProfile({ ...profile, founded_year: parseInt(e.target.value) || 2024 })} /></div>
            <Button onClick={saveProfile} disabled={saving} className="bg-emerald-600 hover:bg-emerald-700">{saving ? "Saving..." : "Save Profile"}</Button>
            {msg && <p className="text-sm text-emerald-600">{msg}</p>}
          </CardContent>
        </Card>
        <div className="space-y-6">
          <ProviderStatus providers={providers} />
          <ProviderSettings />
        </div>
      </div>
    </div>
  );
}
