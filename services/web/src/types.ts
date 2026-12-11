// Typy zgodne z kontraktem API (docs/proces/SPEC-API.md).

export const SOURCES = ['www', 'facebook', 'instagram', 'tiktok', 'youtube'] as const;
export type Source = (typeof SOURCES)[number];

export const RISK_LEVELS = ['wysokie', 'średnie', 'niskie'] as const;
export type RiskLevel = (typeof RISK_LEVELS)[number];

export const STATUSES = ['nowy', 'w analizie', 'potwierdzony', 'odrzucony'] as const;
export type Status = (typeof STATUSES)[number];

export const MODULES = ['M1', 'M2', 'M3'] as const;
export type ModuleId = (typeof MODULES)[number];

export const MODULE_NAMES: Record<ModuleId, string> = {
  M1: 'M1 · podmioty trzecie',
  M2: 'M2 · informacja o ryzyku',
  M3: 'M3 · doradztwo bez zezwolenia',
};

export type ChecklistStatus = 'spełniony' | 'niespełniony' | 'nie dotyczy';

export interface ChecklistItem {
  id: string;
  name: string;
  status: ChecklistStatus;
  reason: string;
  basis: string;
  weight: number;
  quote: string | null;
}

export interface Entity {
  name: string;
  in_register: boolean;
  on_warning_list: boolean;
  /** Skąd pochodzi wpis na liście ostrzeżeń: import listy KNF albo dane demonstracyjne. */
  source?: 'KNF' | 'demo';
  reason?: string;
  source_date?: string | null;
}

export interface Proportion {
  gain_chars: number;
  risk_chars: number;
  ratio: number;
}

export interface ModuleResult {
  score: number;
  checklist: ChecklistItem[];
}

/** Rekord na liście (bez pełnego tekstu). */
export interface RecordSummary {
  id: number;
  url: string;
  source: Source;
  title: string;
  author: string;
  entity: Entity | null;
  module: ModuleId;
  score: number;
  risk_level: RiskLevel;
  status: Status;
  collected_at: string;
  /** Data publikacji z metadanych strony lub posta (null, gdy nieznana). */
  published_at?: string | null;
  proportion?: Proportion;
  /** Prawie duplikat wcześniejszego materiału (podobieństwo Jaccarda 4-gramów >= 0,8). */
  duplicate_of?: { id: number; similarity: number } | null;
}

/** Sygnały z posta social: hasztagi i linki wychodzące. */
export interface Signals {
  hashtags: string[];
  links: string[];
  affiliate_links: string[];
}

/** Pełny rekord (szczegóły). */
export interface FullRecord extends RecordSummary {
  text: string;
  proportion: Proportion;
  checklist: ChecklistItem[];
  modules?: Partial<Record<ModuleId, ModuleResult>>;
  signals?: Signals | null;
}

export interface Filters {
  from: string;
  to: string;
  source: Source | '';
  risk: RiskLevel | '';
  module: ModuleId | '';
  status: Status | '';
}

export const EMPTY_FILTERS: Filters = { from: '', to: '', source: '', risk: '', module: '', status: '' };

export type TrendPoint = { date: string } & Record<RiskLevel, number>;

export interface CurvePoint {
  threshold: number;
  precision: number;
  recall: number;
  fp: number;
  fn: number;
}

export interface Calibration {
  threshold: number;
  tp: number;
  fp: number;
  fn: number;
  tn: number;
  precision: number;
  recall: number;
  curve: CurvePoint[];
}

export interface AnalyzeTextInput {
  text: string;
  author: string;
  source: Source;
}

export interface StatusUpdate {
  id: number;
  status: Status;
}

/** Materiał należący do kampanii. */
export interface CampaignMember {
  id: number;
  author: string;
  source: Source | 'tekst';
  title: string;
  score: number;
}

/** Kampania: ten sam scenariusz, link partnerski lub podmiot u wielu autorów (ADR-006). */
export interface Campaign {
  id: number;
  size: number;
  authors: string[];
  sources: string[];
  entity: Entity | null;
  max_score: number;
  risk_level: RiskLevel;
  first_seen: string | null;
  last_seen: string | null;
  reasons: string[];
  shared_phrases: string[];
  records: CampaignMember[];
}

/** Skuteczność zbierania treści. */
export interface CollectorStats {
  queued: number;
  started: number;
  finished: number;
  failed: number;
  success_rate: number | null;
  recent_failures: { url: string; error: string }[];
}

/** Stan rejestru w analizatorze. */
export interface RegistryStats {
  warnings_knf: number;
  warnings_demo: number;
  register_demo: number;
  knf_fetched_at: string | null;
}

/** Wspólny interfejs dla prawdziwego API i danych przykładowych. */
export interface Api {
  listRecords(filters: Filters, threshold: number): Promise<RecordSummary[]>;
  getRecord(id: number, threshold: number): Promise<FullRecord>;
  updateStatus(id: number, status: Status): Promise<StatusUpdate>;
  collect(url: string, source: Source): Promise<{ job_id: string }>;
  analyzeText(input: AnalyzeTextInput): Promise<FullRecord>;
  trend(days: number, threshold: number): Promise<TrendPoint[]>;
  calibration(threshold: number, module: ModuleId | ''): Promise<Calibration>;
  campaigns(threshold: number): Promise<Campaign[]>;
  collectorStats(): Promise<CollectorStats>;
  registryStats(): Promise<RegistryStats>;
}

export interface LiveHandlers {
  onNew: (record: RecordSummary) => void;
  onAlert: (record: RecordSummary) => void;
  onUpdated: (update: StatusUpdate) => void;
  onConnection: (connected: boolean) => void;
}

/** Źródło zdarzeń na żywo (Socket.io albo symulacja w trybie mock). */
export type LiveSubscribe = (handlers: LiveHandlers) => () => void;
