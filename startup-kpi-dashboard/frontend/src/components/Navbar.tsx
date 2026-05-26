"use client";
import { useAuth } from "@/hooks/useAuth";
import { Bell } from "lucide-react";

export default function Navbar() {
  const { user } = useAuth();

  return (
    <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6">
      <h2 className="text-lg font-semibold text-slate-800">Startup KPI Dashboard</h2>
      <div className="flex items-center gap-4">
        <button className="relative p-2 text-slate-500 hover:text-slate-700">
          <Bell className="h-5 w-5" />
        </button>
        <div className="flex items-center gap-2">
          <div className="h-8 w-8 rounded-full bg-emerald-600 flex items-center justify-center text-white text-sm font-medium">
            {user?.full_name?.charAt(0) || "U"}
          </div>
          <span className="text-sm text-slate-700">{user?.full_name}</span>
        </div>
      </div>
    </header>
  );
}
