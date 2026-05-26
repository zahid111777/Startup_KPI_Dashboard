"use client";
import { useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Send, Bot, User } from "lucide-react";
import api from "@/lib/api";

interface Message {
  role: "user" | "assistant";
  content: string;
}

const suggestions = [
  "When will we break even?",
  "Is our churn rate healthy?",
  "What's killing our runway?",
  "Is our CAC sustainable?",
];

export default function StartupQAChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async (question: string) => {
    if (!question.trim()) return;
    const userMsg: Message = { role: "user", content: question };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await api.post("/insights/qa", { question });
      setMessages((prev) => [...prev, { role: "assistant", content: res.data.content }]);
    } catch {
      setMessages((prev) => [...prev, { role: "assistant", content: "Sorry, I couldn't process that question. Please try again." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card>
      <CardContent className="p-4">
        <h3 className="text-sm font-semibold text-slate-700 mb-4">Ask About Your KPIs</h3>
        {messages.length === 0 && (
          <div className="grid grid-cols-2 gap-2 mb-4">
            {suggestions.map((s) => (
              <button key={s} onClick={() => sendMessage(s)} className="text-left text-xs p-2 border rounded-lg hover:bg-emerald-50 hover:border-emerald-300 text-slate-600 transition-colors">
                {s}
              </button>
            ))}
          </div>
        )}
        <div className="space-y-3 max-h-96 overflow-y-auto mb-4">
          {messages.map((msg, i) => (
            <div key={i} className={`flex gap-2 ${msg.role === "user" ? "justify-end" : ""}`}>
              {msg.role === "assistant" && <Bot className="h-5 w-5 text-emerald-600 mt-0.5 shrink-0" />}
              <div className={`text-sm rounded-lg p-3 max-w-[80%] ${msg.role === "user" ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-700"}`}>
                {msg.content}
              </div>
              {msg.role === "user" && <User className="h-5 w-5 text-slate-400 mt-0.5 shrink-0" />}
            </div>
          ))}
          {loading && (
            <div className="flex gap-2">
              <Bot className="h-5 w-5 text-emerald-600 mt-0.5" />
              <div className="bg-slate-100 rounded-lg p-3 text-sm text-slate-500">Thinking...</div>
            </div>
          )}
        </div>
        <div className="flex gap-2">
          <Input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask a question..." onKeyDown={(e) => e.key === "Enter" && sendMessage(input)} />
          <Button onClick={() => sendMessage(input)} disabled={loading} size="icon" className="bg-emerald-600 hover:bg-emerald-700">
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
