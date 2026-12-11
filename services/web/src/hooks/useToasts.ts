import { useCallback, useEffect, useRef, useState } from 'react';
import type { RecordSummary } from '../types';

export interface Toast {
  key: string;
  record: RecordSummary;
}

const TOAST_MS = 10_000;
const MAX_TOASTS = 4;

export function useToasts() {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const timers = useRef(new Map<string, ReturnType<typeof setTimeout>>());

  const dismiss = useCallback((key: string) => {
    setToasts((prev) => prev.filter((t) => t.key !== key));
    const timer = timers.current.get(key);
    if (timer) clearTimeout(timer);
    timers.current.delete(key);
  }, []);

  const push = useCallback(
    (record: RecordSummary) => {
      const key = `${record.id}-${Date.now()}`;
      setToasts((prev) => [{ key, record }, ...prev].slice(0, MAX_TOASTS));
      timers.current.set(key, setTimeout(() => dismiss(key), TOAST_MS));
    },
    [dismiss],
  );

  useEffect(() => {
    const map = timers.current;
    return () => map.forEach((t) => clearTimeout(t));
  }, []);

  return { toasts, push, dismiss };
}
