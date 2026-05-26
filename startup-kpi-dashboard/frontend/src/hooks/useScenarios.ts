"use client";
import { useState, useCallback } from "react";
import api from "@/lib/api";

export function useScenarios() {
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchScenarios = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.get("/scenarios");
      setScenarios(res.data);
    } catch {
      setScenarios([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const createScenario = async (data: any) => {
    const res = await api.post("/scenarios", data);
    await fetchScenarios();
    return res.data;
  };

  const deleteScenario = async (id: number) => {
    await api.delete(`/scenarios/${id}`);
    await fetchScenarios();
  };

  return { scenarios, loading, fetchScenarios, createScenario, deleteScenario };
}
