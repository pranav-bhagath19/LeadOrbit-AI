"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { PageHeader } from "@/components/navigation";
import { Card, CardContent, CardHeader, CardTitle, Badge, Button, Separator } from "@/components/ui";
import { ExternalLink, FileText, ChevronRight, Clock, ShieldCheck } from "lucide-react";

export default function LeadDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id as string;
  const [lead, setLead] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getLead(id).then((r) => { setLead(r.data || r); setLoading(false); }).catch(() => setLoading(false));
  }, [id]);

  if (loading) return (
    <div className="flex h-[400px] items-center justify-center"><SpinnerInline /></div>
  );
  if (!lead) return <div className="text-gray-500">Lead not found.</div>;

  const profile = lead.applicant_profile;
  const assessment = lead.lead_assessment;
  const draft = lead.response_draft;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <PageHeader title={lead.title} description={`r/${lead.subreddit} · ${lead.score} ↑ · ${lead.num_comments} comments`} />
        <div className="flex gap-2">
          <a href={lead.permalink} target="_blank" rel="noopener noreferrer" className="flex items-center gap-2 text-sm font-medium text-[#3b63f3] hover:underline">
            <ExternalLink className="h-4 w-4" /> Original post
          </a>
          <Button onClick={() => router.push(`/leads/${id}/review`)}>Review response</Button>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-12">
        {/* Post */}
        <Card className="border">
          <CardHeader>
            <CardTitle className="text-sm">Reddit post</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-2 mb-2">
              <Badge variant="gray">{lead.subreddit}</Badge>
              <Badge variant="default">{lead.intent_category || "n/a"}</Badge>
            </div>
            <p className="text-gray-700 whitespace-pre-wrap break-words">{lead.body || "(no body)"}</p>
            <Separator />
            <div className="flex gap-4 text-xs text-gray-500">
              <span>Score: {lead.score}</span>
              <span>Comments: {lead.num_comments}</span>
              <span>Collected: {new Date(lead.collected_at).toLocaleString()}</span>
            </div>
          </CardContent>
        </Card>

        {/* Profile */}
        <Card className="border">
          <CardHeader>
            <CardTitle className="text-sm">Applicant profile</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {!profile ? (
              <p className="text-xs text-gray-500">No profile extracted.</p>
            ) : (
              <>
                <div className="text-xs font-semibold text-gray-600 uppercase">Degree</div>
                <div className="text-sm">{profile.degree || "—"}</div>
                <div className="text-xs font-semibold text-gray-600 uppercase">GPA / CGPA</div>
                <div className="text-sm">{profile.gpa || "—"}</div>
                <div className="text-xs font-semibold text-gray-600 uppercase">GRE</div>
                <div className="text-sm">{profile.gre_score || "—"}</div>
                <div className="text-xs font-semibold text-gray-600 uppercase">English test</div>
                <div className="text-sm">{profile.english_test || "—"}</div>
                <div className="text-xs font-semibold text-gray-600 uppercase">Target country</div>
                <div className="text-sm">{profile.target_country || "—"}</div>
                <div className="text-xs font-semibold text-gray-600 uppercase">Intake</div>
                <div className="text-sm">{profile.intake || "—"}</div>
                <div className="text-xs font-semibold text-gray-600 uppercase">Universities</div>
                <div className="text-sm text-gray-600">{profile.target_universities?.join(", ") || "—"}</div>
              </>
            )}
          </CardContent>
        </Card>

        {/* Assessment */}
        <Card className="border">
          <CardHeader>
            <CardTitle className="text-sm">Lead assessment</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center gap-2">
              <Badge variant={assessment?.qualification_status === "qualified" ? "success" : assessment?.qualification_status === "skipped" ? "destructive" : "default"}>
                {(assessment?.qualification_status || "pending").charAt(0).toUpperCase() + (assessment?.qualification_status || "pending").slice(1)}
              </Badge>
              <Badge variant="gray">{assessment?.urgency || "—"}</Badge>
            </div>
            <div className="grid gap-2">
              <div><div className="text-xs font-semibold text-gray-600 uppercase">Intent score</div><div className="text-lg font-bold">{assessment?.intent_score ?? "—"}/10</div></div>
              <div><div className="text-xs font-semibold text-gray-600 uppercase">Relevance</div><div className="text-lg font-bold">{assessment?.relevance_score ?? "—"}</div></div>
              <div><div className="text-xs font-semibold text-gray-600 uppercase">Confidence</div><div className="text-lg font-bold">{assessment?.confidence_score ?? "—"}</div></div>
            </div>
            <Separator />
            <div className="text-xs text-gray-700">{assessment?.explanation || "No explanation."}</div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="text-sm">AI response draft</CardTitle>
            <div className="flex gap-2">
              {draft && draft.status !== "approved" && (
                <Button onClick={() => api.approveDraft(id).then(() => router.push(`/leads/${id}`))}><ShieldCheck className="h-4 w-4 mr-2" /> Approve</Button>
              )}
              {draft && (
                <Button variant="outline" onClick={() => api.skipDraft(id, { rejection_reason: "Not suitable" }).then(() => router.push(`/leads/${id}`))}>Skip</Button>
              )}
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="bg-gray-50 border rounded-lg p-4 text-sm text-gray-700 whitespace-pre-wrap break-words min-h-[120px]">
            {draft?.draft_text || draft?.edited_text || "No draft generated yet."}
          </div>
          {draft && (
            <div className="mt-3 flex items-center gap-4 text-xs text-gray-500">
              <span>Status: {draft.status}</span>
              {draft.reviewed_at && <span>Reviewed {new Date(draft.reviewed_at).toLocaleString()}</span>}
              {draft.quality_score != null && <span>Quality: {(draft.quality_score * 100).toFixed(0)}%</span>}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function SpinnerInline() {
  return <svg className="animate-spin h-6 w-6 text-[#3b63f3]" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" /></svg>;
}
