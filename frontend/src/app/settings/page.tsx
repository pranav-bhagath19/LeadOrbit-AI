"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { PageHeader } from "@/components/navigation";
import { Card, CardContent, CardHeader, CardTitle, Button, Input, Label, Separator, Badge } from "@/components/ui";
import { LogOut, ShieldCheck, Database, Globe, Key } from "lucide-react";

export default function SettingsPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  async function changePassword(e: React.FormEvent) {
    e.preventDefault();
    setMessage("");
    try {
      // Registration-based demo: create a new admin user to rotate credentials.
      await api.register(email, password, "admin");
      setMessage("Admin credentials rotated (demo). Log in with the new email.");
    } catch (e: any) {
      setMessage(e.message || "Update failed.");
    }
  }

  async function logout() {
    api.logout();
    window.location.href = "/login";
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Settings" description="Account, security, and integration configuration." />

      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Account</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">Demo account</p>
              <p className="text-xs text-gray-500">Email/password auth via backend. Roles: admin, reviewer.</p>
            </div>
            <ShieldCheck className="h-5 w-5 text-blue-500" />
          </div>
          <Separator />
          <form onSubmit={changePassword} className="space-y-3">
            <Label>New admin email</Label>
            <Input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="admin@consultancy.com" required />
            <Label>New admin password</Label>
            <Input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
            <Button type="submit" className="w-full">Rotate credentials</Button>
            {message && <p className={`text-sm ${message.includes("failed") ? "text-red-600" : "text-green-600"}`}>{message}</p>}
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Integrations</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {[
            { name: "Reddit (PRAW, read-only)", icon: <Globe className="h-4 w-4" />, detail: "Subreddits: gradadmissions, MSCS, studyAbroad, Indian_Academia" },
            { name: "Google Gemini", icon: <Key className="h-4 w-4" />, detail: "Gemini 1.5 Flash for extraction, scoring, drafting" },
            { name: "PostgreSQL", icon: <Database className="h-4 w-4" />, detail: "leads, assessments, drafts, automation logs" },
            { name: "n8n / Slack / Google Sheets", icon: <ShieldCheck className="h-4 w-4" />, detail: "Awaiting credentials — workflows documented" },
          ].map((item) => (
            <div key={item.name} className="flex items-center gap-3 p-3 rounded-lg border border-gray-100 bg-gray-50">
              {item.icon}
              <div className="flex-1">
                <p className="font-medium text-gray-900">{item.name}</p>
                <p className="text-xs text-gray-500">{item.detail}</p>
              </div>
              <Badge variant="gray">{item.name.startsWith("n8n") ? "Awaiting credentials" : "Configured"}</Badge>
            </div>
          ))}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Security</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">Sign out</p>
              <p className="text-xs text-gray-500">Clear session and return to login.</p>
            </div>
            <Button variant="destructive" onClick={logout}><LogOut className="h-4 w-4 mr-2" /> Sign out</Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
