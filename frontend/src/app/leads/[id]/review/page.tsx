"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { PageHeader } from "@/components/navigation";
import { Card, CardContent, CardHeader, CardTitle, Badge, Button, Textarea, Input, Label, Separator } from "@/components/ui";
import { FileText, ShieldCheck, X, Mail, ArrowLeft } from "lucide-react";

export default function ResponseReviewPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const [draft, setDraft] = useState<any>(null);
  const [lead, setLead] = useState<any>(null);
  const [edited, setEdited] = useState("");
  const [status, setStatus] = useState("draft");
  const [rejectionReason, setRejectionReason] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    Promise.all([api.getLeadDraft(id), api.getLead(id)]).then(([d, l]) => {
      setDraft(d.data || d);
      setLead(l.data || l);
      setEdited((d.data || d)?.draft_text || (d.data || d)?.edited_text || "");
      setStatus((d.data || d)?.status || "draft");
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [id]);

  if (loading) return (
    <div className="flex h-[400px] items-center justify-center"><SpinnerInline /></div>
  );
  if (!draft) return <div className="text-gray-500">Draft not found.</div>;

  async function save() {
    setSaving(true);
    try {
      await api.updateDraft(id, { draft_text: edited, edited_text: edited, status });
      setMessage("Draft saved.");
      setTimeout(() => setMessage(""), 2000);
    } catch (e: any) {
      setMessage("Save failed: " + e.message);
    } finally {
      setSaving(false);
    }
  }

  async function approve() {
    setSaving(true);
    try {
      await api.approveDraft(id);
      router.push(`/leads/${id}`);
    } catch (e: any) {
      setMessage("Approve failed: " + e.message);
    } finally {
      setSaving(false);
    }
  }

  async function skipLead() {
    setSaving(true);
    try {
      await api.skipDraft(id, { rejection_reason: rejectionReason || undefined });
      router.push(`/leads/${id}`);
    } catch (e: any) {
      setMessage("Skip failed: " + e.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <Button variant="outline" onClick={() => router.back()}>
          <ArrowLeft className="h-4 w-4 mr-2" /> Back to lead
        </Button>
        <PageHeader title="Response review" description={`Editing draft for r/${lead?.subreddit}`} />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="border">
          <CardHeader>
            <CardTitle className="text-sm">Draft editor</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <Label>Response text</Label>
            <Textarea value={edited} onChange={(e) => setEdited(e.target.value)} className="h-64" />
            <Separator />
            <Label>Status</Label>
            <div className="flex gap-2">
              <Button variant={status === "draft" ? "default" : "outline"} onClick={() => setStatus("draft")}>Draft</Button>
              <Button variant={status === "edited" ? "default" : "outline"} onClick={() => setStatus("edited")}>Edited</Button>
            </div>
            <div className="flex gap-2">
              <Button onClick={save} disabled={saving} className="w-full">{saving ? "Saving…" : "Save changes"}</Button>
            </div>
            {message && <p className={`text-sm ${message.includes("failed") ? "text-red-600" : "text-green-600"}`}>{message}</p>}
          </CardContent>
        </Card>

        <Card className="border">
          <CardHeader>
            <CardTitle className="text-sm">Decision</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-gray-600">Human approval is required before any response is used externally. The platform never auto-publishes to Reddit.</p>
            <Separator />
            <div className="space-y-2">
              <Button onClick={approve} disabled={saving} className="w-full">
                <ShieldCheck className="h-4 w-4 mr-2" /> Approve for use
              </Button>
              <div className="flex flex-col gap-1">
                <Label htmlFor="reason">Rejection reason (for Skip)</Label>
                <Input id="reason" value={rejectionReason} onChange={(e) => setRejectionReason(e.target.value)} placeholder="Why skip this lead?" />
              </div>
              <Button variant="destructive" onClick={skipLead} disabled={saving} className="w-full">
                <X className="h-4 w-4 mr-2" /> Skip lead
              </Button>
            </div>
            <Separator />
            <div className="text-xs text-gray-500">
              Approved responses are recorded with reviewer identity and timestamp for audit.
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Source post</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-2 mb-2">
            <Badge variant="gray">{lead?.subreddit}</Badge>
            <Badge variant="default">{lead?.intent_category || "n/a"}</Badge>
          </div>
          <div className="bg-gray-50 border rounded-lg p-3 text-sm text-gray-700 whitespace-pre-wrap break-words">
            {lead?.title}\n{lead?.body || ""}
          </div>
          <a href={lead?.permalink} target="_blank" rel="noopener noreferrer" className="mt-2 text-sm font-medium text-[#3b63f3] hover:underline flex items-center gap-2">
            <Mail className="h-4 w-4" /> View on Reddit
          </a>
        </CardContent>
      </Card>
    </div>
  );
}

function SpinnerInline() {
  return <svg className="animate-spin h-6 w-6 text-[#3b63f3]" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" /></svg>;
}
