// Atrapa API do trybu VITE_MOCK=1: te same sygnatury co prawdziwe API, dane w pamięci przeglądarki.
import { riskFor } from '../risk';
import type {
  Api,
  Calibration,
  Campaign,
  CurvePoint,
  Filters,
  FullRecord,
  LiveSubscribe,
  RecordSummary,
  TrendPoint,
} from '../types';
import { LIVE_TEMPLATES, TEMPLATES, seeded, templateToRecord } from './mockData';
import { ApiError } from './http';

const DAY_MS = 86_400_000;
const LATENCY_MS = 250;
const LIVE_FIRST_MS = 15_000;
const LIVE_EVERY_MS = 45_000;
const ALERT_THRESHOLD = 0.7;

const now = Date.now();
const isoDaysAgo = (days: number, hours = 0) => new Date(now - days * DAY_MS - hours * 3_600_000).toISOString();

let store: FullRecord[] = TEMPLATES.map((t, i) => templateToRecord(t, 100 - i, isoDaysAgo(i * 2, i * 3)));
let nextId = 101;
let liveIndex = 0;

const delay = <T,>(value: T): Promise<T> => new Promise((resolve) => setTimeout(() => resolve(value), LATENCY_MS));

function withRisk<T extends RecordSummary>(r: T, threshold: number): T {
  return { ...r, risk_level: riskFor(r.score, threshold) };
}

function summary(r: FullRecord): RecordSummary {
  const { text: _text, checklist: _checklist, modules: _modules, ...rest } = r;
  return rest;
}

function matches(r: RecordSummary, f: Filters): boolean {
  const day = r.collected_at.slice(0, 10);
  return (
    (!f.module || r.module === f.module) &&
    (!f.source || r.source === f.source) &&
    (!f.risk || r.risk_level === f.risk) &&
    (!f.status || r.status === f.status) &&
    (!f.from || day >= f.from) &&
    (!f.to || day <= f.to)
  );
}

// Kampania przykładowa: jeden scenariusz u czterech autorów.
const MOCK_CAMPAIGNS: Omit<Campaign, 'risk_level'>[] = [
  {
    id: 1,
    size: 4,
    authors: ['anka.finanse', 'kuba inwestuje', 'pawel_na_swoim', 'zuza.money'],
    sources: ['facebook', 'instagram', 'tiktok', 'youtube'],
    entity: { name: 'CryptoMax Pro', in_register: false, on_warning_list: true },
    max_score: 0.95,
    first_seen: isoDaysAgo(9),
    last_seen: isoDaysAgo(5),
    reasons: ['wspólny link partnerski: cryptomax-pro.example/start', 'ten sam podmiot: CryptoMax Pro'],
    shared_phrases: ['automatyczny bot handluje 24 godziny na dobę i gwarantuje zysk 3% dziennie'],
    records: [
      { id: 100, author: '@anka.finanse', source: 'facebook', title: 'Trzy miesiące temu', score: 0.95 },
      { id: 99, author: '@pawel_na_swoim', source: 'instagram', title: 'Nie wiedziałem nic', score: 0.9 },
    ],
  },
];

// Historia wyników z 14 dni do wykresu trendu.
const rand = seeded(2026);
const history = Array.from({ length: 14 * 9 }, (_, i) => ({
  date: isoDaysAgo(Math.floor(i / 9)).slice(0, 10),
  score: Math.min(0.99, rand() * (0.6 + (i % 5) * 0.1)),
}));

// Zbiór etykietowany do kalibracji: wynik modelu + etykieta eksperta.
const labeled = Array.from({ length: 120 }, (_, i) => {
  const violation = i % 3 !== 0;
  const r = rand();
  return { score: violation ? 0.35 + r * 0.65 : r * 0.7, violation };
});

function confusion(threshold: number) {
  let tp = 0;
  let fp = 0;
  let fn = 0;
  let tn = 0;
  labeled.forEach(({ score, violation }) => {
    const flagged = score >= threshold;
    if (flagged && violation) tp += 1;
    else if (flagged) fp += 1;
    else if (violation) fn += 1;
    else tn += 1;
  });
  const precision = tp + fp === 0 ? 1 : tp / (tp + fp);
  const recall = tp + fn === 0 ? 0 : tp / (tp + fn);
  return { tp, fp, fn, tn, precision, recall };
}

const round2 = (x: number) => Math.round(x * 100) / 100;

export const mockApi: Api = {
  listRecords: (f, threshold) =>
    delay(store.map((r) => withRisk(summary(r), threshold)).filter((r) => matches(r, f))),

  getRecord: (id, threshold) => {
    const found = store.find((r) => r.id === id);
    if (!found) return Promise.reject(new ApiError(`Nie znaleziono rekordu ${id}.`, 404));
    return delay(withRisk(found, threshold));
  },

  updateStatus: (id, status) => {
    store = store.map((r) => (r.id === id ? { ...r, status } : r));
    return delay({ id, status });
  },

  collect: (url) => {
    if (!/^https?:\/\//.test(url)) return Promise.reject(new ApiError('Adres musi zaczynać się od http:// lub https://.', 422));
    return delay({ job_id: `mock-${Date.now().toString(36)}` });
  },

  analyzeText: (input) => {
    const gain = (input.text.match(/zysk|zarob|gwarant|%/gi) ?? []).length * 20;
    const risk = (input.text.match(/ryzyk|strat|utrat/gi) ?? []).length * 25;
    const score = round2(Math.min(0.95, Math.max(0.05, 0.3 + gain / 200 - risk / 200)));
    const record: FullRecord = {
      ...templateToRecord(
        {
          ...TEMPLATES[0],
          url: 'wklejony-tekst',
          title: input.text.slice(0, 60),
          author: input.author || 'nieznany',
          source: input.source,
          entity: { name: 'nie rozpoznano', in_register: false, on_warning_list: false },
          score,
          text: input.text,
          gain,
          risk,
          checklist: [],
        },
        nextId,
        new Date().toISOString(),
      ),
      risk_level: riskFor(score, 0.5),
    };
    nextId += 1;
    store = [record, ...store];
    return delay(record);
  },

  trend: (days, threshold) => {
    const points: TrendPoint[] = Array.from({ length: days }, (_, i) => ({
      date: isoDaysAgo(days - 1 - i).slice(0, 10),
      wysokie: 0,
      średnie: 0,
      niskie: 0,
    }));
    const byDate = new Map(points.map((p) => [p.date, p]));
    const all = [...history, ...store.map((r) => ({ date: r.collected_at.slice(0, 10), score: r.score }))];
    const counts = new Map<string, TrendPoint>();
    all.forEach(({ date, score }) => {
      const base = counts.get(date) ?? byDate.get(date);
      if (!base) return;
      const level = riskFor(score, threshold);
      counts.set(date, { ...base, [level]: base[level] + 1 });
    });
    return delay(points.map((p) => counts.get(p.date) ?? p));
  },

  calibration: (threshold) => {
    const curve: CurvePoint[] = Array.from({ length: 19 }, (_, i) => {
      const t = round2(0.05 + i * 0.05);
      const c = confusion(t);
      return { threshold: t, precision: round2(c.precision), recall: round2(c.recall), fp: c.fp, fn: c.fn };
    });
    const c = confusion(threshold);
    const result: Calibration = {
      threshold,
      ...c,
      precision: round2(c.precision),
      recall: round2(c.recall),
      curve,
    };
    return delay(result);
  },

  campaigns: (threshold) => delay(MOCK_CAMPAIGNS.map((c) => ({ ...c, risk_level: riskFor(c.max_score, threshold) }))),

  collectorStats: () =>
    delay({ queued: 0, started: 1, finished: 42, failed: 2, success_rate: 0.955, recent_failures: [] }),

  registryStats: () =>
    delay({ warnings_knf: 583, warnings_demo: 2, register_demo: 3, knf_fetched_at: new Date().toISOString() }),
};

/** Symulacja Socket.io: co pewien czas „przychodzi” nowy materiał, wysoki wynik wywołuje alert. */
export const mockSubscribe: LiveSubscribe = (handlers) => {
  const emit = () => {
    const template = LIVE_TEMPLATES[liveIndex % LIVE_TEMPLATES.length];
    liveIndex += 1;
    const record = templateToRecord(template, nextId, new Date().toISOString());
    nextId += 1;
    store = [record, ...store];
    const s = withRisk(summary(record), 0.5);
    handlers.onNew(s);
    if (record.score >= ALERT_THRESHOLD) handlers.onAlert(s);
  };
  const connectTimer = setTimeout(() => handlers.onConnection(true), 0);
  let interval: ReturnType<typeof setInterval> | undefined;
  const first = setTimeout(() => {
    emit();
    interval = setInterval(emit, LIVE_EVERY_MS);
  }, LIVE_FIRST_MS);
  return () => {
    clearTimeout(connectTimer);
    clearTimeout(first);
    if (interval) clearInterval(interval);
  };
};
