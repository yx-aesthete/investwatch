import type { Toast } from '../hooks/useToasts';
import { formatPercent } from '../risk';

interface ToastsProps {
  toasts: Toast[];
  onOpen: (id: number) => void;
  onDismiss: (key: string) => void;
}

export function Toasts({ toasts, onOpen, onDismiss }: ToastsProps) {
  return (
    <div className="toasts" aria-live="assertive">
      {toasts.map((t) => (
        <div key={t.key} className="toast" role="alert">
          <div className="toast-head">
            <strong>Alert: wysokie ryzyko</strong>
            <button type="button" className="toast-close" aria-label="Zamknij alert" onClick={() => onDismiss(t.key)}>
              ×
            </button>
          </div>
          <div className="toast-body">
            {t.record.title}
            <div className="muted small">
              {t.record.author} · {t.record.source} · wynik {formatPercent(t.record.score)}
            </div>
          </div>
          <button
            type="button"
            className="btn btn-small"
            onClick={() => {
              onOpen(t.record.id);
              onDismiss(t.key);
            }}
          >
            Otwórz szczegóły
          </button>
        </div>
      ))}
    </div>
  );
}
