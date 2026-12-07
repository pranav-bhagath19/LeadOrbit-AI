"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { PageHeader } from "@/components/navigation";
import { Card, CardContent, CardHeader, CardTitle, Badge, Separator } from "@/components/ui";
import { BarChart, Bar, LineChart, Line, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { Users, Clock, CheckCircle, FileText } from "lucide-react";

const COLORS = ["#3b63f3", "#6366f1", "#0ea5e9", "#10b981", "#f59e0b", "#ef4444"];

export default function AnalyticsPage() {
  const [overview, setOverview] = useState<any>(null);
  const [leadsOverTime, setLeadsOverTime] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    async function load() {
      try {
        const [o, l] = await Promise.all([
          api.analyticsOverview(),
          api.analyticsLeads(),
        ]);
        if (mounted) {
          setOverview(o.data || o);
          setLeadsOverTime(l.data || []);
        }
      } catch {
        if (mounted) setOverview({ intent_distribution: [], qualification_distribution: [], urgency_distribution: [], total_leads: 0 });
      } finally {
        if (mounted) setLoading(false);
      }
    }
    load();
    return () => { mounted = false; };
  }, []);

  if (loading) return (
    <div className="flex h-[400px] items-center justify-center"><SpinnerInline /></div>
  );

  const intentDist = (overview?.intent_distribution || []).slice(0, 6);
  const qualDist = (overview?.qualification_distribution || []);
  const urgencyDist = (overview?.urgency_distribution || []);

  return (
    <div className="space-y-6">
      <PageHeader title="Analytics" description="Lead qualification trends and intent distribution." />

      <div className="grid gap-4 md:grid-cols-4">
        <StatCard icon={<Users className="h-5 w-5" />} label="Total leads" value={overview?.total_leads ?? 0} color="text-blue-600" />
        <StatCard icon={<CheckCircle className="h-5 w-5" />} label="Qualified" value={qualDist.find((d: any) => d.status === "qualified")?.count ?? 0} color="text-green-600" />
        <StatCard icon={<Clock className="h-5 w-5" />} label="High urgency" value={urgencyDist.find((d: any) => d.urgency === "high")?.count ?? 0} color="text-amber-600" />
        <StatCard icon={<FileText className="h-5 w-5" />} label="Pending review" value={qualDist.find((d: any) => d.status === "pending")?.count ?? 0} color="text-purple-600" />
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        <Card>
          <CardHeader><CardTitle>Leads over time</CardTitle></CardHeader>
          <CardContent>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={leadsOverTime}>
                  <defs>
                    <linearGradient id="colorLeads" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b63f3" stopOpacity={0.8} />
                      <stop offset="95%" stopColor="#3b63f3" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <Line type="monotone" dataKey="count" stroke="#3b63f3" strokeWidth={2} dot={false} fillOpacity={1} fill="#3b63f3" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Intent distribution</CardTitle></CardHeader>
          <CardContent>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={intentDist}
                    dataKey="count"
                    nameKey="category"
                    cx="50%"
                    cy="50%"
                    outerRadius={90}
                    fill="#8884d8"
                    label
                  >
                    {intentDist.map((_: any, i: number) => <Cell key={`cell-${i}`} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Qualification status</CardTitle></CardHeader>
          <CardContent>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={qualDist} dataKey="count" nameKey="status" cx="50%" cy="50%" outerRadius={90} label>
                    {qualDist.map((_: any, i: number) => <Cell key={`cellq-${i}`} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader><CardTitle>Urgency distribution</CardTitle></CardHeader>
        <CardContent>
          <div className="h-48 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={urgencyDist}>
                <Bar dataKey="count" fill="#3b63f3" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function StatCard({ icon, label, value, color }: { icon: React.ReactNode; label: string; value: number; color: string }) {
  return (
    <Card className="p-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs font-medium text-gray-500">{label}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
        <div className={`h-10 w-10 rounded-lg ${color.replace("-600", "-100")} flex items-center justify-center ${color}`}>
          {icon}
        </div>
      </div>
    </Card>
  );
}

function SpinnerInline() {
  return <svg className="animate-spin h-6 w-6 text-[#3b63f3]" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" /></svg>;
}
