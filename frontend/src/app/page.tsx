"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { PageHeader } from "@/components/navigation";
import { Card, CardContent, CardHeader, CardTitle, Badge, Table, Tbody, Td, Th, Thead, Tr, Button, Spinner } from "@/components/ui";
import { ArrowUpRight, TrendingUp, Users, Clock, CheckCircle, FileText } from "lucide-react";

const KPI = [
  { label: "Posts discovered", key: "total_posts_discovered", icon: Users, color: "text-blue-600" },
  { label: "Relevant posts", key: "relevant_posts", icon: FileText, color: "text-indigo-600" },
  { label: "Qualified leads", key: "qualified_leads", icon: CheckCircle, color: "text-green-600" },
  { label: "High-priority leads", key: "high_priority_leads", icon: Clock, color: "text-amber-600" },
  { label: "Pending approvals", key: "pending_approvals", icon: FileText, color: "text-purple-600" },
  { label: "Approved responses", key: "approved_responses", icon: CheckCircle, color: "text-emerald-600" },
];

export default function OverviewPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.dashboard().then((r) => { setData(r.data || r); setLoading(false); }).catch(() => setLoading(false));
  }, []);

  if (loading) return (
    <div className="flex h-[400px] items-center justify-center"><Spinner /></div>
  );
  if (!data) return <div className="text-gray-500">No data available.</div>;

  return (
    <div className="space-y-6">
      <PageHeader title="Overview" description="Discover. Qualify. Engage." />
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {KPI.map((k) => (
          <Card key={k.key} className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-gray-500">{k.label}</p>
                <p className="text-2xl font-bold text-gray-900">{data[k.key] ?? 0}</p>
              </div>
              <div className={`h-10 w-10 rounded-lg ${k.color.replace("-600", "-100")} flex items-center justify-center ${k.color}`}>
                <k.icon className="h-5 w-5" />
              </div>
            </div>
          </Card>
        ))}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Recent leads</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <Thead>
                <Tr>
                  <Th>Title</Th>
                  <Th>Subreddit</Th>
                  <Th>Score</Th>
                  <Th>Intent</Th>
                  <Th>Status</Th>
                </Tr>
              </Thead>
              <Tbody>
                {(data.recent_leads || []).slice(0, 8).map((lead: any) => (
                  <Tr key={lead.id}>
                    <Td className="font-medium">{lead.title}</Td>
                    <Td><Badge variant="gray">{lead.subreddit}</Badge></Td>
                    <Td>{lead.score}</Td>
                    <Td><Badge variant="default">{lead.intent_category || "-"}</Badge></Td>
                    <Td><Badge variant={lead.draft_status === "approved" ? "success" : lead.draft_status === "skipped" ? "destructive" : "default"}>{(lead.draft_status || "draft").charAt(0).toUpperCase() + (lead.draft_status || "draft").slice(1)}</Badge></Td>
                  </Tr>
                ))}
              </Tbody>
            </Table>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Latest automation activity</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <Thead>
                <Tr><Th>Workflow</Th><Th>Status</Th><Th>Message</Th></Tr>
              </Thead>
              <Tbody>
                {(data.latest_automation_activity || []).slice(0, 8).map((log: any) => (
                  <Tr key={log.id}>
                    <Td>{log.workflow_name}</Td>
                    <Td><Badge variant={log.status === "success" ? "success" : "destructive"}>{log.status}</Badge></Td>
                    <Td className="text-gray-500 text-sm">{log.message}</Td>
                  </Tr>
                ))}
              </Tbody>
            </Table>
          </CardContent>
        </Card>
      </div>

      <Card className="mt-4">
        <CardHeader>
          <CardTitle>Run ingestion</CardTitle>
        </CardHeader>
        <CardContent>
          <Button onClick={() => api.runIngestion().then((r) => { setData({ ...data, inserted: r.data.inserted }); alert(`Ingestion complete: ${r.data.inserted} new, ${r.data.skipped} skipped (demo: ${r.data.demo_mode}).`); })} className="flex items-center gap-2">
            <ArrowUpRight className="h-4 w-4" /> Ingest new Reddit posts
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
