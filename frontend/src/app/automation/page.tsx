"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { PageHeader } from "@/components/navigation";
import { Card, CardContent, CardHeader, CardTitle, Badge, Button, Table, Tbody, Td, Th, Thead, Tr } from "@/components/ui";
import { Activity, Play, AlertTriangle } from "lucide-react";

export default function AutomationPage() {
  const [activity, setActivity] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");

  useEffect(() => {
    api.dashboard().then((r) => {
      setActivity((r.data || r).latest_automation_activity || []);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  async function runIngestion() {
    setLoading(true);
    try {
      const r = await api.runIngestion();
      setMessage(`Ingestion complete: ${r.data.inserted} new, ${r.data.skipped} skipped (demo: ${r.data.demo_mode}).`);
      api.dashboard().then((d) => setActivity((d.data || d).latest_automation_activity || []));
    } catch (e: any) {
      setMessage("Ingestion failed: " + e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Automation activity" description="n8n orchestration logs and ingestion triggers." />

      <div className="flex gap-2">
        <Button onClick={runIngestion} disabled={loading}>
          <Play className="h-4 w-4 mr-2" /> Run ingestion now
        </Button>
        <Badge variant={message.includes("demo") ? "default" : "success"}>{message || "Idle"}</Badge>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent automation logs</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <Table>
            <Thead>
              <Tr><Th>Workflow</Th><Th>Status</Th><Th>Message</Th><Th>Time</Th></Tr>
            </Thead>
            <Tbody>
              {activity.length === 0 ? (
                <Tr><Td colSpan={4} className="text-center py-8 text-gray-500">No automation activity yet. Run ingestion to generate logs.</Td></Tr>
              ) : (
                activity.map((log: any) => (
                  <Tr key={log.id}>
                    <Td>{log.workflow_name}</Td>
                    <Td><Badge variant={log.status === "success" ? "success" : "destructive"}>{log.status}</Badge></Td>
                    <Td className="text-sm text-gray-600">{log.message}</Td>
                    <Td className="text-xs text-gray-400">{new Date(log.created_at).toLocaleString()}</Td>
                  </Tr>
                ))
              )}
            </Tbody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Configured integrations</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">n8n orchestration</p>
              <p className="text-xs text-gray-500">Workflows exported to <code>automation/n8n/workflows/</code>. Import into n8n and point webhooks at <code>/api/webhooks/n8n/lead-event</code>.</p>
            </div>
            <Badge variant="gray">Awaiting credentials</Badge>
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Slack notifications</p>
              <p className="text-xs text-gray-500">Qualified-lead alerts posted to configured Slack channel.</p>
            </div>
            <Badge variant="gray">Awaiting credentials</Badge>
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Google Sheets sync</p>
              <p className="text-xs text-gray-500">Lead info and approval status synchronized to a sheet.</p>
            </div>
            <Badge variant="gray">Awaiting credentials</Badge>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
