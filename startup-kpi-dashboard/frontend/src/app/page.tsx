"use client";
import Link from "next/link";
import { TrendingUp, BarChart3, GitBranch, Users, FileText, Brain } from "lucide-react";
import { Button } from "@/components/ui/button";

const features = [
  { icon: BarChart3, title: "KPI Tracking", desc: "Track MRR, ARR, churn, CAC, LTV, and burn rate in real-time" },
  { icon: GitBranch, title: "Scenario Planning", desc: "Model optimistic, realistic, and pessimistic growth scenarios" },
  { icon: Users, title: "Cohort Analysis", desc: "Visualize customer retention with heatmap cohort tables" },
  { icon: FileText, title: "Investor PDF", desc: "Generate professional investor update PDFs in one click" },
  { icon: Brain, title: "AI Commentary", desc: "Get CFO-level narrative insights powered by LLMs" },
  { icon: TrendingUp, title: "Runway Forecasting", desc: "Dynamic runway calculation with break-even detection" },
];

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-[#F0FDF4] to-white">
      <header className="container mx-auto px-6 py-6 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <TrendingUp className="h-6 w-6 text-emerald-600" />
          <span className="font-bold text-xl text-slate-800">KPI Dashboard</span>
        </div>
        <div className="flex gap-3">
          <Link href="/login"><Button variant="outline">Sign In</Button></Link>
          <Link href="/register"><Button className="bg-emerald-600 hover:bg-emerald-700">Get Started</Button></Link>
        </div>
      </header>

      <main className="container mx-auto px-6 py-20 text-center">
        <h1 className="text-5xl font-bold text-slate-900 max-w-3xl mx-auto leading-tight">
          Your Startup&apos;s Financial Command Center — <span className="text-emerald-600">Powered by AI</span>
        </h1>
        <p className="text-xl text-slate-600 mt-6 max-w-2xl mx-auto">
          Track MRR, burn rate, runway, churn, and CAC in one place. Get investor-ready updates in seconds.
        </p>
        <div className="mt-10">
          <Link href="/register"><Button size="lg" className="bg-emerald-600 hover:bg-emerald-700 text-lg px-8 py-6">Set Up My Dashboard</Button></Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-24 text-left">
          {features.map((f) => (
            <div key={f.title} className="bg-white rounded-lg p-6 shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
              <f.icon className="h-8 w-8 text-emerald-600 mb-3" />
              <h3 className="font-semibold text-slate-800 text-lg">{f.title}</h3>
              <p className="text-slate-600 text-sm mt-2">{f.desc}</p>
            </div>
          ))}
        </div>
      </main>

      <footer className="container mx-auto px-6 py-8 border-t border-slate-200 text-center text-sm text-slate-500">
        Startup KPI Dashboard — Built with Next.js, FastAPI, and AI
      </footer>
    </div>
  );
}
