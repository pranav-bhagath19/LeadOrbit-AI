export type Role = "admin" | "reviewer";

export interface User {
  id: string;
  email: string;
  role: Role;
}

export interface RedditPost {
  id: string;
  reddit_post_id: string;
  subreddit: string;
  title: string;
  body: string;
  permalink: string;
  score: number;
  num_comments: number;
  created_at_post: string;
  collected_at: string;
}

export interface ApplicantProfile {
  id: string;
  post_id: string;
  degree: string | null;
  gpa: string | null;
  gre_score: string | null;
  english_test: string | null;
  target_country: string | null;
  target_universities: string[] | null;
  intake: string | null;
  work_experience: string | null;
  research_experience: string | null;
  extracted_data: Record<string, unknown> | null;
}

export interface LeadAssessment {
  id: string;
  post_id: string;
  intent_category: string;
  intent_score: number;
  relevance_score: number;
  confidence_score: number;
  urgency: "low" | "medium" | "high";
  qualification_status: "pending" | "qualified" | "skipped" | "rejected";
  explanation: string;
}

export interface ResponseDraft {
  id: string;
  post_id: string;
  draft_text: string;
  quality_score: number | null;
  status: "draft" | "edited" | "approved" | "skipped" | "rejected";
  edited_text: string | null;
  created_at: string;
  reviewed_at: string | null;
  reviewed_by: string | null;
}

export interface AutomationLog {
  id: string;
  workflow_name: string;
  status: "success" | "failure" | "partial";
  message: string;
  created_at: string;
}

export interface LeadDetail extends RedditPost {
  applicant_profile: ApplicantProfile | null;
  lead_assessment: LeadAssessment | null;
  response_draft: ResponseDraft | null;
}

export interface PaginatedResponse<T> {
  data: T[];
  meta: {
    page: number;
    page_size: number;
    total: number;
    total_pages: number;
    has_next: boolean;
    has_prev: boolean;
  };
}

export interface DashboardOverview {
  total_posts_discovered: number;
  relevant_posts: number;
  qualified_leads: number;
  high_priority_leads: number;
  pending_approvals: number;
  approved_responses: number;
  recent_leads: RedditPost[];
  latest_automation_activity: AutomationLog[];
}

export interface AnalyticsOverview {
  total_leads: number;
  intent_distribution: { category: string; count: number }[];
  qualification_distribution: { status: string; count: number }[];
  urgency_distribution: { urgency: string; count: number }[];
}

export interface AnalyticsLeads {
  day: string;
  count: number;
}

export interface IngestionStats {
  inserted: number;
  skipped: number;
  total: number;
  demo_mode: boolean;
}
