export type ChatRole = "user" | "assistant";

export type ChatMessage = {
  role: ChatRole;
  content: string;
};

export type SourceRef = {
  case_id: string;
  title: string;
  document_name: string;
};

export type ResponsibilityPercentages = {
  a: number;
  b: number;
};

export type ChatResponse = {
  status: "success" | "no_evidence";
  answer: string;
  sources: SourceRef[];
  responsibility?: ResponsibilityPercentages | null;
  message?: string | null;
};

export type DisplayMessage = ChatMessage & {
  sources?: SourceRef[];
  responsibility?: ResponsibilityPercentages | null;
};

export type IndexStatus = {
  status: string;
  document_name?: string | null;
  chunk_count: number;
  message?: string | null;
  updated_at?: string | null;
};
