import { io } from 'socket.io-client';
import type { LiveSubscribe, RecordSummary, StatusUpdate } from '../types';

/** Zdarzenia na żywo z API przez Socket.io (ścieżka /socket.io, ten sam host). */
export const socketSubscribe: LiveSubscribe = (handlers) => {
  const socket = io({ path: '/socket.io', transports: ['websocket', 'polling'], reconnectionDelayMax: 10000 });
  socket.on('connect', () => handlers.onConnection(true));
  socket.on('disconnect', () => handlers.onConnection(false));
  socket.on('connect_error', () => handlers.onConnection(false));
  socket.on('record:new', (r: RecordSummary) => handlers.onNew(r));
  socket.on('alert:high', (r: RecordSummary) => handlers.onAlert(r));
  socket.on('record:updated', (u: StatusUpdate) => handlers.onUpdated(u));
  return () => {
    socket.removeAllListeners();
    socket.disconnect();
  };
};
