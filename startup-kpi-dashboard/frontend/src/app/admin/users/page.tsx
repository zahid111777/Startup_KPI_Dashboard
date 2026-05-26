"use client";
import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Trash2, Shield } from "lucide-react";
import RoleGuard from "@/components/RoleGuard";
import api from "@/lib/api";

export default function AdminUsersPage() {
  const [users, setUsers] = useState<any[]>([]);

  const fetchUsers = () => { api.get("/admin/users").then((r) => setUsers(r.data)).catch(() => {}); };
  useEffect(fetchUsers, []);

  const toggleRole = async (id: number, currentRole: string) => {
    const newRole = currentRole === "admin" ? "user" : "admin";
    await api.put(`/admin/users/${id}/role`, { role: newRole });
    fetchUsers();
  };

  const deleteUser = async (id: number) => {
    if (!confirm("Delete this user?")) return;
    await api.delete(`/admin/users/${id}`);
    fetchUsers();
  };

  return (
    <RoleGuard requiredRole="admin">
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-slate-800">User Management</h1>
        <Card>
          <CardHeader><CardTitle>All Users</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-3">
              {users.map((u) => (
                <div key={u.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div>
                    <span className="font-medium">{u.email}</span>
                    <Badge variant={u.role === "admin" ? "default" : "secondary"} className="ml-2">{u.role}</Badge>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={() => toggleRole(u.id, u.role)}><Shield className="h-3 w-3 mr-1" />{u.role === "admin" ? "Demote" : "Promote"}</Button>
                    <Button variant="ghost" size="sm" onClick={() => deleteUser(u.id)}><Trash2 className="h-3 w-3 text-red-400" /></Button>
                  </div>
                </div>
              ))}
              {users.length === 0 && <p className="text-slate-500 text-sm">No users found.</p>}
            </div>
          </CardContent>
        </Card>
      </div>
    </RoleGuard>
  );
}
