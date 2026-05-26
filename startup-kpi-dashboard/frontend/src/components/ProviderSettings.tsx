"use client";
import { useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import api from "@/lib/api";

export default function ProviderSettings() {
  const [provider, setProvider] = useState("groq");
  const [apiKey, setApiKey] = useState("");
  const [status, setStatus] = useState<string | null>(null);

  const handleSave = async () => {
    try {
      await api.put("/settings/providers", { provider, api_key: apiKey });
      setStatus("Saved successfully");
      setApiKey("");
    } catch {
      setStatus("Failed to save");
    }
  };

  const handleTest = async () => {
    try {
      const res = await api.post("/settings/providers/test");
      setStatus(res.data.status === "success" ? `Connected to ${res.data.provider} (${res.data.model})` : `Error: ${res.data.message}`);
    } catch {
      setStatus("Connection test failed");
    }
  };

  return (
    <Card>
      <CardContent className="p-4 space-y-4">
        <h3 className="text-sm font-semibold text-slate-700">Update API Key</h3>
        <div>
          <Label>Provider</Label>
          <select value={provider} onChange={(e) => setProvider(e.target.value)} className="w-full mt-1 border rounded-md p-2 text-sm">
            <option value="groq">Groq</option>
            <option value="openrouter">OpenRouter</option>
            <option value="openai">OpenAI</option>
            <option value="gemini">Gemini</option>
          </select>
        </div>
        <div>
          <Label>API Key</Label>
          <Input type="password" value={apiKey} onChange={(e) => setApiKey(e.target.value)} placeholder="Enter API key..." className="mt-1" />
        </div>
        <div className="flex gap-2">
          <Button onClick={handleSave} className="bg-emerald-600 hover:bg-emerald-700">Save</Button>
          <Button onClick={handleTest} variant="outline">Test Connection</Button>
        </div>
        {status && <p className="text-sm text-slate-600">{status}</p>}
      </CardContent>
    </Card>
  );
}
