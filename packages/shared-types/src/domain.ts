export type SourceType =
  | "earnings_audio"
  | "earnings_transcript"
  | "sec_filing"
  | "news"
  | "social_media";

export type NarrativeSide = "management" | "market" | "regulatory" | "analyst";

export type ClaimPolarity = "positive" | "negative" | "neutral" | "mixed";

export type ConfidenceLanguage = "assertive" | "cautious" | "qualified" | "promotional";

export type DriftBand = "stable" | "emerging" | "shifting";

export type ContradictionType =
  | "current_vs_prior_statement"
  | "current_vs_filing"
  | "public_vs_management";

export type ContradictionSeverity = "low" | "medium" | "high";

export type ToneSignalType =
  | "hesitation"
  | "pace_shift"
  | "pause_cluster"
  | "delivery_instability"
  | "confidence_mismatch";

export type QAHotspotType =
  | "evasive_answer"
  | "vague_answer"
  | "repeated_concern"
  | "new_issue";

export type ReportType = "pre_earnings" | "post_earnings";

export type EvidenceRef = {
  evidence_id: string;
  source_item_id: string;
  quote: string;
  url?: string | null;
  speaker?: string | null;
  page?: number | null;
  timestamp_ms?: number | null;
};

export type Company = {
  company_id: string;
  ticker: string;
  name: string;
  sector?: string | null;
  primary_exchange?: string | null;
  fiscal_calendar?: string | null;
  watchlist_enabled: boolean;
};

export type SourceItem = {
  source_item_id: string;
  company_id: string;
  source_type: SourceType;
  title: string;
  published_at: string;
  quarter: string;
  source_label: string;
  url?: string | null;
  external_id: string;
  narrative_side: NarrativeSide;
  content: string;
  metadata: Record<string, unknown>;
  source_key: string;
};

export type Claim = {
  claim_id: string;
  company_id: string;
  source_item_id: string;
  quarter: string;
  topic: string;
  statement: string;
  polarity: ClaimPolarity;
  confidence_language: ConfidenceLanguage;
  importance_score: number;
  specificity_score: number;
  evidence: EvidenceRef[];
  extracted_at: string;
  evidence_count: number;
};

export type TopicState = {
  company_id: string;
  quarter: string;
  topic: string;
  mention_count: number;
  sentiment_score: number;
  management_confidence_score: number;
  specificity_score: number;
  omission_signal: boolean;
  drift_score: number;
  drift_band: DriftBand;
};

export type Contradiction = {
  contradiction_id: string;
  company_id: string;
  topic: string;
  contradiction_type: ContradictionType;
  severity: ContradictionSeverity;
  current_claim_id: string;
  reference_claim_id: string;
  score: number;
  rationale: string;
  evidence: EvidenceRef[];
};

export type ToneEvent = {
  tone_event_id: string;
  company_id: string;
  source_item_id: string;
  signal_type: ToneSignalType;
  speaker: string;
  start_ms: number;
  end_ms: number;
  confidence_score: number;
  note: string;
  duration_ms: number;
};

export type QAHotspot = {
  hotspot_id: string;
  company_id: string;
  source_item_id: string;
  topic: string;
  hotspot_type: QAHotspotType;
  question_speaker: string;
  answer_speaker: string;
  significance_score: number;
  concern_count: number;
  excerpt: string;
  evidence: EvidenceRef[];
  is_recurring: boolean;
};

export type ReportSection = {
  section_id: string;
  title: string;
  body: string;
  evidence: EvidenceRef[];
};

export type Report = {
  report_id: string;
  company_id: string;
  report_type: ReportType;
  quarter: string;
  generated_at: string;
  executive_summary: string;
  sections: ReportSection[];
  evidence_appendix: EvidenceRef[];
  section_ids: string[];
};

export type GraphAttributeValue = string | number | boolean | null;

export type GraphNodeType = "company" | "source_item" | "claim" | "topic" | "evidence";

export type GraphEdgeType =
  | "company_has_source_item"
  | "company_has_claim"
  | "claim_about_topic"
  | "claim_supported_by_source_item"
  | "claim_supported_by_evidence";

export type ClaimGraphNode = {
  node_id: string;
  node_type: GraphNodeType;
  label: string;
  attributes: Record<string, GraphAttributeValue>;
};

export type ClaimGraphEdge = {
  edge_id: string;
  edge_type: GraphEdgeType;
  source_node_id: string;
  target_node_id: string;
  attributes: Record<string, GraphAttributeValue>;
};

export type ClaimGraphSnapshot = {
  company_id: string;
  store_name: string;
  synced_at: string;
  nodes: ClaimGraphNode[];
  edges: ClaimGraphEdge[];
  node_count: number;
  edge_count: number;
};

export type CompaniesResponse = {
  companies: Company[];
};

export type CompanyNarrativeSnapshotResponse = {
  company: Company;
  source_items: SourceItem[];
  claims: Claim[];
  topic_states: TopicState[];
  contradictions: Contradiction[];
  tone_events: ToneEvent[];
  qa_hotspots: QAHotspot[];
  report: Report;
};

export type ClaimGraphResponse = {
  graph: ClaimGraphSnapshot;
};

export type TopicStatesResponse = {
  company_id: string;
  topic_states: TopicState[];
};

export type ContradictionsResponse = {
  company_id: string;
  contradictions: Contradiction[];
};

export type CompanyIntelligenceResponse = {
  company: Company;
  topic_states: TopicState[];
  contradictions: Contradiction[];
  graph: ClaimGraphSnapshot;
};

export type ReportResponse = {
  report: Report;
};

export type CompanyReportResponse = {
  company: Company;
  report: Report;
};

export type LiveSessionStatus = "simulated_live" | "complete";

export type LiveEventType =
  | "transcript_chunk"
  | "claim"
  | "contradiction"
  | "qa_hotspot"
  | "tone_signal";

export type LiveSession = {
  session_id: string;
  company_id: string;
  quarter: string;
  status: LiveSessionStatus;
  source_item_id: string;
  source_title: string;
  started_at: string;
  event_count: number;
};

export type LiveConsoleEvent = {
  event_id: string;
  event_type: LiveEventType;
  event_time_ms: number;
  title: string;
  detail: string;
  speaker?: string | null;
  related_ids: string[];
};

export type CompanyLiveConsoleResponse = {
  company: Company;
  session: LiveSession;
  claims: Claim[];
  contradictions: Contradiction[];
  tone_events: ToneEvent[];
  qa_hotspots: QAHotspot[];
  events: LiveConsoleEvent[];
};
