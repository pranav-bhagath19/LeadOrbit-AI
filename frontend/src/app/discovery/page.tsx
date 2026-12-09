"use client";

import { useEffect, useState, useCallback } from "react";
import { api } from "@/lib/api";
import { PageHeader } from "@/components/navigation";
import { Card, CardContent, Badge, Button, Input, Table, Tbody, Td, Th, Thead, Tr, Spinner } from "@/components/ui";
import { Search, ChevronLeft, ChevronRight } from "lucide-react";

const SUBREDDITS = ["gradadmissions", "MSCS", "studyAbroad", "Indian_Academia"];
const INTENTS = ["Profile evaluation", "University shortlisting", "SOP assistance", "Scholarship inquiry", "Application guidance", "Visa-related inquiry", "General admissions question", "Irrelevant"];
const STATUSES = ["pending", "qualified", "skipped", "rejected"];
const URGENCIES = ["low", "medium", "high"];

export default function DiscoveryPage() {
  const [leads, setLeads] = useState<any[]>([]);
  const [meta, setMeta] = useState<any>({ page: 1, page_size: 20, total: 0, total_pages: 1 });
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [subreddit, setSubreddit] = useState("");
  const [intent, setIntent] = useState("");
  const [status, setStatus] = useState("");
  const [urgency, setUrgency] = useState("");
  const [sortBy, setSortBy] = useState("collected_at");
  const [sortOrder, setSortOrder] = useState("desc");

  const fetchLeads = useCallback(async () => {
    setLoading(true);
    const params = new URLSearchParams({
      page: String(meta.page),
      page_size: String(meta.page_size),
      sort_by: sortBy,
      sort_order: sortOrder,
    });
    if (query) params.set("search", query);
    if (subreddit) params.set("subreddit", subreddit);
    if (intent) params.set("intent_category", intent);
    if (status) params.set("qualification_status", status);
    if (urgency) params.set("urgency", urgency);
    try {
      const r = await api.listLeads(params);
      setLeads(r.data || []);
      setMeta(r.meta || meta);
    } finally {
      setLoading(false);
    }
  }, [query, subreddit, intent, status, urgency, sortBy, sortOrder, meta.page, meta.page_size]);

  useEffect(() => { fetchLeads(); }, [fetchLeads]);

  if (loading) return (
    <div className="flex h-[400px] items-center justify-center"><Spinner /></div>
  );

  return (
    <div className="space-y-6">
      <PageHeader title="Lead Discovery" description="Discover, filter, and review admissions leads from monitored Reddit communities." />

      <div className="flex flex-col lg:flex-row gap-4 items-end lg:items-center">
        <div className="flex w-full flex-1 gap-2">
          <Input placeholder="Search titles and bodies" value={query} onChange={(e) => { setQuery(e.target.value); setMeta({ ...meta, page: 1 }); }} />
          <Button onClick={fetchLeads}><Search className="h-4 w-4 mr-2" /> Search</Button>
        </div>
      </div>

      <div className="grid gap-2 md:grid-cols-4">
        <select
          value={subreddit}
          onChange={(e) => { setSubreddit(e.target.value); setMeta({ ...meta, page: 1 }); }}
          className="w-full h-9 rounded-md border border-gray-200 bg-white px-3 py-1 text-sm outline-none focus:border-[#3b63f3]"
        >
          <option value="">Subreddit</option>
          {SUBREDDITS.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <select
          value={intent}
          onChange={(e) => { setIntent(e.target.value); setMeta({ ...meta, page: 1 }); }}
          className="w-full h-9 rounded-md border border-gray-200 bg-white px-3 py-1 text-sm outline-none focus:border-[#3b63f3]"
        >
          <option value="">Intent</option>
          {INTENTS.map((i) => (
            <option key={i} value={i}>{i}</option>
          ))}
        </select>
        <select
          value={status}
          onChange={(e) => { setStatus(e.target.value); setMeta({ ...meta, page: 1 }); }}
          className="w-full h-9 rounded-md border border-gray-200 bg-white px-3 py-1 text-sm outline-none focus:border-[#3b63f3]"
        >
          <option value="">Status</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <select
          value={urgency}
          onChange={(e) => { setUrgency(e.target.value); setMeta({ ...meta, page: 1 }); }}
          className="w-full h-9 rounded-md border border-gray-200 bg-white px-3 py-1 text-sm outline-none focus:border-[#3b63f3]"
        >
          <option value="">Urgency</option>
          {URGENCIES.map((u) => (
            <option key={u} value={u}>{u}</option>
          ))}
        </select>
      </div>

      <Card>
        <CardContent className="p-0">
          <Table>
            <Thead>
              <Tr>
                <Th>Title</Th>
                <Th>Subreddit</Th>
                <Th>Intent</Th>
                <Th>Score</Th>
                <Th>Urgency</Th>
                <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500">Status</th>
                <Th className="w-32">Actions</Th>
              </Tr>
            </Thead>
            <Tbody>
              {leads.map((lead: any) => (
                <Tr key={lead.id}>
                  <Td className="font-medium max-w-xs truncate">{lead.title}</Td>
                  <Td><Badge variant="gray">{lead.subreddit}</Badge></Td>
                  <Td><Badge variant="default">{lead.intent_category || "-"}</Badge></Td>
                  <Td>{lead.score}</Td>
                  <Td><Badge variant="gray">{lead.urgency || "-"}</Badge></Td>
                  <td><Badge variant={lead.qualification_status === "qualified" ? "success" : lead.qualification_status === "skipped" ? "destructive" : "default"}>{(lead.qualification_status || "pending").charAt(0).toUpperCase() + (lead.qualification_status || "pending").slice(1)}</Badge></td>
                  <Td>
                    <a href={`/leads/${lead.id}`} className="text-[#3b63f3] text-sm font-medium hover:underline">View</a>
                  </Td>
                </Tr>
              ))}
              {leads.length === 0 && (
                <Tr><Td colSpan={7} className="text-center py-8 text-gray-500">No leads found. Run ingestion from the dashboard.</Td></Tr>
              )}
            </Tbody>
          </Table>
        </CardContent>
      </Card>

      <div className="flex items-center justify-between">
        <div className="text-sm text-gray-600">
          Page {meta.page} of {Math.max(1, meta.total_pages)} ({meta.total} leads)
        </div>
        <div className="flex gap-2">
          <Button variant="outline" disabled={meta.page <= 1} onClick={() => setMeta({ ...meta, page: meta.page - 1 })}>
            <ChevronLeft className="h-4 w-4" />
          </Button>
          <Button variant="outline" disabled={meta.page >= meta.total_pages} onClick={() => setMeta({ ...meta, page: meta.page + 1 })}>
            <ChevronRight className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  );
}
