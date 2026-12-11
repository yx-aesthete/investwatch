import { useCallback, useEffect, useState } from 'react';
import { api } from '../api';
import { riskFor } from '../risk';
import type { Filters, RecordSummary, StatusUpdate } from '../types';
import { errorMessage } from './useApiData';

function matchesFilters(r: RecordSummary, f: Filters): boolean {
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

/** Lista rekordów: pobieranie wg filtrów i progu oraz aktualizacje na żywo. */
export function useRecords(filters: Filters, threshold: number) {
  const [records, setRecords] = useState<RecordSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .listRecords(filters, threshold)
      .then((list) => {
        if (!active) return;
        setRecords(list);
        setError(null);
      })
      .catch((err: unknown) => {
        if (active) setError(errorMessage(err));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [filters, threshold, reloadKey]);

  const reload = useCallback(() => setReloadKey((k) => k + 1), []);

  /** Nowy rekord z Socket.io: poziom ryzyka liczymy wg bieżącego progu, dodajemy, jeśli pasuje do filtrów. */
  const addLive = useCallback(
    (incoming: RecordSummary) => {
      const r = { ...incoming, risk_level: riskFor(incoming.score, threshold) };
      if (!matchesFilters(r, filters)) return;
      setRecords((prev) => (prev.some((x) => x.id === r.id) ? prev : [r, ...prev]));
    },
    [filters, threshold],
  );

  const applyStatus = useCallback((u: StatusUpdate) => {
    setRecords((prev) => prev.map((r) => (r.id === u.id ? { ...r, status: u.status } : r)));
  }, []);

  return { records, loading, error, reload, addLive, applyStatus };
}
