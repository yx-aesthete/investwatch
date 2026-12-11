import { useEffect, useRef, useState } from 'react';
import { subscribeLive } from '../api';
import type { LiveHandlers } from '../types';

/** Subskrypcja zdarzeń na żywo. Handlery trzymamy w ref, żeby nie łączyć się ponownie przy każdym renderze. */
export function useLive(handlers: Omit<LiveHandlers, 'onConnection'>): boolean {
  const [connected, setConnected] = useState(false);
  const ref = useRef(handlers);
  ref.current = handlers;

  useEffect(
    () =>
      subscribeLive({
        onNew: (r) => ref.current.onNew(r),
        onAlert: (r) => ref.current.onAlert(r),
        onUpdated: (u) => ref.current.onUpdated(u),
        onConnection: setConnected,
      }),
    [],
  );

  return connected;
}
