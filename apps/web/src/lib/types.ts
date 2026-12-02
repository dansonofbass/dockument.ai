export type Evidence = {
  page: number;
  quote: string;
  char_start: number;
  char_end: number;
  match: string;
  bounding_box?: number[] | null;
  bounding_box_origin?: string | null;
};
export type Extraction = {
  id?: string;
  job_id?: string;
  category: string;
  status: string;
  source_verified: boolean;
  requires_review: boolean;
  method: string;
  warning?: string | null;
  values: {
    raw_value: string;
    normalized_value: string;
    evidence: Evidence[];
  }[];
  reviews?: {
    status: string;
    normalized_value?: string | null;
    note: string;
    created_at: string;
  }[];
};
export type Page = { number: number; text: string; ocr: boolean };
export type Sample = {
  id: string;
  filename: string;
  parser: string;
  duration_seconds: number;
  pages: Page[];
  results: Extraction[];
};
export type Job = {
  id: string;
  state: string;
  stage: string;
  error: string | null;
  attempts: number;
  config: { parser: string; provider: string };
};
export type Document = {
  id: string;
  filename: string;
  page_count: number;
  created_at: string;
  job: Job | null;
  canonical?: { pages: Page[]; parser: string; warnings: string[] } | null;
};
