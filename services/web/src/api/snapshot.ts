// Wersja demonstracyjna bez serwera (VITE_SNAPSHOT=1): prawdziwe wyniki silnika zapisane przez
// scripts/eksport_demo.py w public/demo/*.json. Nowej treści nie analizujemy: to robi pełny system on-premise.
import { riskFor } from '../risk';
import type {
  Api,
  Calibration,
  Campaign,
  CollectorStats,
  Filters,
  FullRecord,
  LiveSubscribe,
  RecordSummary,
  RegistryStats,
  Status,
  TrendPoint,
} from '../types';
import { ApiError } from './http';

export const SNAPSHOT_DATE = '21.11.2026';
const UNAVAILABLE =
  'W wersji demonstracyjnej analiza nowych treści jest wyłączona: pełny system działa on-premise (Docker, model lokalny). ' +
  'Wklej jeden z przykładów z opisu projektu albo przejrzyj zapisane materiały, kampanie i notatki do sprawy.';

const cache = new Map<string, Promise<unknown>>();
function load<T>(name: string): Promise<T> {
  if (!cache.has(name)) {
    cache.set(
      name,
      fetch(`${import.meta.env.BASE_URL}demo/${name}.json`).then((res) => {
        if (!res.ok) throw new ApiError(`Nie udało się wczytać danych demonstracyjnych (${name}).`, res.status);
        return res.json();
      }),
    );
  }
  return cache.get(name) as Promise<T>;
}

// Zmiany statusu działają w tej karcie przeglądarki (bez zapisu na serwerze).
const statusOverrides = new Map<number, Status>();

function withState<T extends RecordSummary>(r: T, threshold: number): T {
  return { ...r, status: statusOverrides.get(r.id) ?? r.status, risk_level: riskFor(r.score, threshold) };
}

function matches(r: RecordSummary, f: Filters): boolean {
  const day = (r.published_at ?? r.collected_at).slice(0, 10);
  return (
    (!f.module || r.module === f.module) &&
    (!f.source || r.source === f.source) &&
    (!f.risk || r.risk_level === f.risk) &&
    (!f.status || r.status === f.status) &&
    (!f.from || day >= f.from) &&
    (!f.to || day <= f.to)
  );
}

const normalize = (s: string): string => s.replace(/\s+/g, ' ').trim().toLowerCase();

/** Klucz jak w eksporcie Pythona: moduł|próg co 0,05 zapisany jak str(float) („0.0”, „0.05”, „1.0”). */
function calibrationKey(module: string, threshold: number): string {
  const t = Math.round(threshold * 20) / 20;
  return `${module}|${Number.isInteger(t) ? `${t}.0` : String(t)}`;
}

export const snapshotApi: Api = {
  listRecords: async (f, threshold) => {
    const rows = await load<RecordSummary[]>('records');
    return rows.map((r) => withState(r, threshold)).filter((r) => matches(r, f));
  },
  getRecord: async (id, threshold) => {
    const details = await load<Record<string, FullRecord>>('details');
    const found = details[String(id)];
    if (!found) throw new ApiError(`Nie ma takiego rekordu (${id}).`, 404);
    return withState(found, threshold);
  },
  updateStatus: async (id, status) => {
    statusOverrides.set(id, status);
    return { id, status };
  },
  collect: async () => {
    throw new ApiError(UNAVAILABLE);
  },
  analyzeText: async (input) => {
    const details = await load<Record<string, FullRecord>>('details');
    const wanted = normalize(input.text);
    const found = Object.values(details).find((d) => normalize(d.text) === wanted);
    if (!found) throw new ApiError(UNAVAILABLE);
    return withState(found, 0.5);
  },
  trend: async () => load<TrendPoint[]>('trend'),
  calibration: async (threshold, module) => {
    const all = await load<Record<string, Calibration>>('calibration');
    const hit = all[calibrationKey(module, threshold)] ?? all[calibrationKey('', threshold)];
    if (!hit) throw new ApiError('Brak zapisanej kalibracji dla tego progu.');
    return hit;
  },
  campaigns: async (threshold) => {
    const rows = await load<Campaign[]>('campaigns');
    return rows.map((c) => ({ ...c, risk_level: riskFor(c.max_score, threshold) }));
  },
  collectorStats: async () => load<CollectorStats>('collector'),
  registryStats: async () => load<RegistryStats>('registry'),
};

/** Brak zdarzeń na żywo w wersji demonstracyjnej. */
export const snapshotSubscribe: LiveSubscribe = (handlers) => {
  handlers.onConnection(false);
  return () => undefined;
};
