"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";
import { LayoutDashboard, TrendingUp, PlusCircle, BarChart3, Users, GitBranch, Brain, FileText, Settings, Shield, LogOut } from "lucide-react";

const navItems = [
  { href: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { href: "/dashboard/input", label: "Data Entry", icon: PlusCircle },
  { href: "/dashboard/metrics", label: "Metrics", icon: BarChart3 },
  { href: "/dashboard/cohorts", label: "Cohorts", icon: Users },
  { href: "/dashboard/scenarios", label: "Scenarios", icon: GitBranch },
  { href: "/dashboard/insights", label: "AI Insights", icon: Brain },
  { href: "/dashboard/report", label: "Reports", icon: FileText },
  { href: "/dashboard/settings", label: "Settings", icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  return (
    <aside className="w-64 bg-[#1E293B] min-h-screen flex flex-col text-white">
      <div className="p-6 border-b border-slate-700">
        <Link href="/dashboard" className="flex items-center gap-2">
          <TrendingUp className="h-6 w-6 text-emerald-400" />
          <span className="font-bold text-lg">KPI Dashboard</span>
        </Link>
      </div>
      <nav className="flex-1 py-4">
        {navItems.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-6 py-3 text-sm transition-colors ${
                isActive ? "bg-emerald-600/20 text-emerald-400 border-r-2 border-emerald-400" : "text-slate-300 hover:bg-slate-700 hover:text-white"
              }`}
            >
              <item.icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
        {user?.role === "admin" && (
          <Link
            href="/admin"
            className={`flex items-center gap-3 px-6 py-3 text-sm transition-colors ${
              pathname?.startsWith("/admin") ? "bg-emerald-600/20 text-emerald-400" : "text-slate-300 hover:bg-slate-700"
            }`}
          >
            <Shield className="h-4 w-4" />
            Admin
          </Link>
        )}
      </nav>
      <div className="p-4 border-t border-slate-700">
        <div className="text-sm text-slate-400 mb-2">{user?.full_name}</div>
        <button onClick={logout} className="flex items-center gap-2 text-sm text-slate-400 hover:text-red-400 transition-colors">
          <LogOut className="h-4 w-4" />
          Sign Out
        </button>
      </div>
    </aside>
  );
}
