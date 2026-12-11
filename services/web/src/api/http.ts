import type {
  AnalyzeTextInput,
  Api,
  Calibration,
  Campaign,
  CollectorStats,
  RegistryStats,
  Filters,
  FullRecord,
  ModuleId,
  RecordSummary,
  Source,
  Status,
  StatusUpdate,
  TrendPoint,
} from '../types';

export class ApiError extends Error {
  readonly status?: number;
  constructor(message: string, status?: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

async function readDetail(res: Response): Promise<string> {
  try {
    const body: unknown = await res.json();
    if (body && typeof body === 'object' && 'detail' in body) {
      const detail = (body as { detail: unknown }).detail;
      return typeof detail === 'string' ? detail : JSON.stringify(detail);
    }
  } catch {
    // Treść błędu nie jest JSON-em: zostaje sam kod HTTP.
  }
  return '';
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, {
      ...init,
      headers: { 'Content-Type': 'application/json', Accept: 'application/json', ...init?.headers },
    });
  } catch {
    throw new ApiError('Brak połączenia z serwerem API. Sprawdź, czy usługa „api” działa.');
  }
  if (!res.ok) {
    const detail = await readDetail(res);
    throw new ApiError(`Serwer API zwrócił błąd ${res.status}${detail ? `: ${detail}` : ''}.`, res.status);
  }
  try {
    return (await res.json()) as T;
  } catch {
    throw new ApiError('Serwer API zwrócił odpowiedź, której nie da się odczytać.');
  }
}

function query(params: Record<string, string | number | undefined>): string {
  const q = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== '') q.set(key, String(value));
  });
  const s = q.toString();
  return s ? `?${s}` : '';
}

export const httpApi: Api = {
  listRecords: (f: Filters, threshold: number) =>
    request<RecordSummary[]>(
      `/api/records${query({
        module: f.module,
        source: f.source,
        risk: f.risk,
        status: f.status,
        from: f.from,
        to: f.to,
        threshold,
      })}`,
    ),
  getRecord: (id: number, threshold: number) =>
    request<FullRecord>(`/api/records/${id}${query({ threshold })}`),
  updateStatus: (id: number, status: Status) =>
    request<StatusUpdate>(`/api/records/${id}`, { method: 'PATCH', body: JSON.stringify({ status }) }),
  collect: (url: string, source: Source) =>
    request<{ job_id: string }>('/api/collect', { method: 'POST', body: JSON.stringify({ url, source }) }),
  analyzeText: (input: AnalyzeTextInput) =>
    request<FullRecord>('/api/analyze-text', { method: 'POST', body: JSON.stringify(input) }),
  trend: (days: number, threshold: number) =>
    request<TrendPoint[]>(`/api/stats/trend${query({ days, threshold })}`),
  calibration: (threshold: number, module: ModuleId | '') =>
    request<Calibration>(`/api/calibration${query({ threshold, module })}`),
  campaigns: (threshold: number) => request<Campaign[]>(`/api/campaigns${query({ threshold })}`),
  collectorStats: () => request<CollectorStats>('/api/stats/collector'),
  registryStats: () => request<RegistryStats>('/api/stats/registry'),
};
