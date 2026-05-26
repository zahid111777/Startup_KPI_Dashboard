"use client";
import { useState, useEffect, useCallback } from "react";
import { getMe, isAuthenticated, logout } from "@/lib/auth";

interface User {
  id: number;
  full_name: string;
  email: string;
  role: string;
  preferred_provider: string;
  is_active: boolean;
}

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchUser = useCallback(async () => {
    if (!isAuthenticated()) {
      setLoading(false);
      return;
    }
    try {
      const data = await getMe();
      setUser(data);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  return { user, loading, logout, refetch: fetchUser };
}
