import { useCallback, useState } from 'react';
import { IS_MOCK, IS_SNAPSHOT, SNAPSHOT_DATE, api } from './api';
import { AddUrlForm } from './components/AddUrlForm';
import { AnalyzeTextForm } from './components/AnalyzeTextForm';
import { CalibrationPanel } from './components/CalibrationPanel';
import { CampaignsPanel } from './components/CampaignsPanel';
import { CollectorStatsCard } from './components/CollectorStatsCard';
import { FiltersBar } from './components/FiltersBar';
import { Header } from './components/Header';
import { RecordDetail } from './components/RecordDetail';
import { RecordsTable } from './components/RecordsTable';
import { Toasts } from './components/Toasts';
import { TrendChart } from './components/TrendChart';
import { useApiData } from './hooks/useApiData';
import { useDebounced } from './hooks/useDebounced';
import { useLive } from './hooks/useLive';
import { useRecordDetail } from './hooks/useRecordDetail';
import { useRecords } from './hooks/useRecords';
import { useToasts } from './hooks/useToasts';
import { DEFAULT_THRESHOLD } from './risk';
import type { AnalyzeTextInput, Filters, Source, Status } from './types';
import { EMPTY_FILTERS } from './types';

const TREND_DAYS = 14;
const THRESHOLD_DEBOUNCE_MS = 250;

export function App() {
  const [filters, setFilters] = useState<Filters>(EMPTY_FILTERS);
  const [thresholdInput, setThresholdInput] = useState(DEFAULT_THRESHOLD);
  const threshold = useDebounced(thresholdInput, THRESHOLD_DEBOUNCE_MS);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [freshIds, setFreshIds] = useState<ReadonlySet<number>>(new Set());
  const [trendKey, setTrendKey] = useState(0);

  const records = useRecords(filters, threshold);
  const detail = useRecordDetail(selectedId, threshold);
  const { toasts, push, dismiss } = useToasts();

  const trend = useApiData(() => api.trend(TREND_DAYS, threshold), `${threshold}|${trendKey}`);
  const calibration = useApiData(
    () => api.calibration(threshold, filters.module),
    `${threshold}|${filters.module}`,
  );

  const campaigns = useApiData(() => api.campaigns(threshold), `${threshold}|${trendKey}`);
  const collector = useApiData(() => api.collectorStats(), String(trendKey));
  const registry = useApiData(() => api.registryStats(), 'registry');

  const connected = useLive({
    onNew: (r) => {
      records.addLive(r);
      setFreshIds((prev) => new Set(prev).add(r.id));
      setTrendKey((k) => k + 1);
    },
    onAlert: push,
    onUpdated: (u) => {
      records.applyStatus(u);
      detail.applyStatus(u.id, u.status);
    },
  });

  const handleStatusChange = useCallback(
    async (status: Status) => {
      const update = await detail.changeStatus(status);
      if (update) records.applyStatus(update);
    },
    [detail, records],
  );

  const handleCollect = useCallback((url: string, source: Source) => api.collect(url, source), []);

  const handleAnalyze = useCallback(
    async (input: AnalyzeTextInput) => {
      const created = await api.analyzeText(input);
      records.reload();
      setTrendKey((k) => k + 1);
      setSelectedId(created.id);
      return created;
    },
    [records],
  );

  const openRecord = useCallback(
    (id: number) => {
      setSelectedId(id);
      setFreshIds((prev) => {
        const next = new Set(prev);
        next.delete(id);
        return next;
      });
    },
    [],
  );

  return (
    <div className="app">
      <Header connected={connected} mock={IS_MOCK} snapshotDate={IS_SNAPSHOT ? SNAPSHOT_DATE : null} />
      <main className="layout">
        <section className="main-col">
          <div className="intake">
            <AddUrlForm onSubmit={handleCollect} />
            <AnalyzeTextForm onSubmit={handleAnalyze} />
          </div>
          <FiltersBar value={filters} onChange={setFilters} onReset={() => setFilters(EMPTY_FILTERS)} />
          <TrendChart data={trend.data} loading={trend.loading} error={trend.error} days={TREND_DAYS} />
          <CampaignsPanel
            data={campaigns.data}
            loading={campaigns.loading}
            error={campaigns.error}
            onOpen={openRecord}
          />
          <RecordsTable
            records={records.records}
            loading={records.loading}
            error={records.error}
            selectedId={selectedId}
            freshIds={freshIds}
            threshold={threshold}
            onSelect={openRecord}
            onRetry={records.reload}
          />
        </section>
        <aside className="side-col">
          <CalibrationPanel
            threshold={thresholdInput}
            onThresholdChange={setThresholdInput}
            module={filters.module}
            data={calibration.data}
            loading={calibration.loading}
            error={calibration.error}
          />
          <CollectorStatsCard data={collector.data} error={collector.error} registry={registry.data} />
        </aside>
      </main>
      {selectedId !== null && (
        <RecordDetail
          record={detail.record}
          loading={detail.loading}
          error={detail.error}
          saving={detail.saving}
          onStatusChange={handleStatusChange}
          onClose={() => setSelectedId(null)}
          campaign={campaigns.data?.find((c) => c.records.some((r) => r.id === selectedId)) ?? null}
          onOpen={openRecord}
        />
      )}
      <Toasts toasts={toasts} onOpen={openRecord} onDismiss={dismiss} />
    </div>
  );
}
