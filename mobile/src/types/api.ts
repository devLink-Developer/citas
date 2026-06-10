export type User = {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  is_email_verified: boolean;
  has_completed_onboarding: boolean;
};

export type AuthResponse = {
  access: string;
  refresh: string;
  user: User;
};

export type InterviewQuestion = {
  code: string;
  order: number;
  phase: string;
  prompt: string;
  analyzes: string[];
  answer_type: string;
  options: unknown[];
  version: string;
};

export type InterviewResponse = {
  id: string;
  question_code: string;
  prompt: string;
  answer_json: { answer: string };
  answered_at: string;
};

export type AnalysisJob = {
  id: string;
  status: "pending" | "running" | "completed" | "failed" | "failed_validation" | "blocked";
  error: string;
};

export type PsychProfile = {
  id: string;
  summary_es: string;
  matching_notes_es: string[];
  traits_json: Record<string, { score: number; confidence: number; rationale_es: string }>;
  category_scores_json: Record<string, { score: number; confidence: number }>;
  risk_flags_json: Record<string, boolean>;
};

export type DatingProfile = {
  id: string;
  display_name: string;
  age: number | null;
  gender: string;
  orientation: string;
  bio: string;
  city: string;
  country: string;
  visibility_status: string;
};

export type MatchSuggestion = {
  id: string;
  candidate: string;
  candidate_profile: DatingProfile | null;
  score: number;
  score_breakdown_json: {
    categories?: Record<string, number>;
    final_score?: number;
    financial_style?: number;
  };
};

export type Conversation = {
  id: string;
  participant_ids: string[];
  last_message_at: string | null;
  last_message: Message | null;
};

export type Message = {
  id: string;
  conversation: string;
  sender: string;
  body: string;
  client_message_id: string;
  status: "sent" | "delivered" | "failed";
  created_at: string;
};
