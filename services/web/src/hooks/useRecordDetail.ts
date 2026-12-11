import { useCallback, useEffect, useState } from 'react';
import { api } from '../api';
import type { FullRecord, Status } from '../types';
import { errorMessage } from './useApiData';

/** Szczegóły wybranego rekordu i zmiana jego statusu (PATCH). */
export function useRecordDetail(id: number | null, threshold: number) {
  const [record, setRecord] = useState<FullRecord | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (id === null) {
      setRecord(null);
      setError(null);
      return;
    }
    let active = true;
    setLoading(true);
    setError(null);
    api
      .getRecord(id, threshold)
      .then((r) => {
        if (active) setRecord(r);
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
  }, [id, threshold]);

  const changeStatus = useCallback(
    async (status: Status) => {
      if (id === null) return null;
      setSaving(true);
      setError(null);
      try {
        const update = await api.updateStatus(id, status);
        setRecord((prev) => (prev && prev.id === update.id ? { ...prev, status: update.status } : prev));
        return update;
      } catch (err: unknown) {
        setError(`Nie udało się zmienić statusu. ${errorMessage(err)}`);
        return null;
      } finally {
        setSaving(false);
      }
    },
    [id],
  );

  const applyStatus = useCallback((recordId: number, status: Status) => {
    setRecord((prev) => (prev && prev.id === recordId ? { ...prev, status } : prev));
  }, []);

  return { record, loading, error, saving, changeStatus, applyStatus };
}
