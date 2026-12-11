import type { ChecklistItem } from '../types';

interface ChecklistProps {
  items: ChecklistItem[];
  foundIds: Set<string>;
  activeId: string | null;
  onSelect: (itemId: string) => void;
}

const ICON: Record<ChecklistItem['status'], { symbol: string; cls: string; label: string }> = {
  spełniony: { symbol: '✓', cls: 'st-ok', label: 'spełniony' },
  niespełniony: { symbol: '✕', cls: 'st-fail', label: 'niespełniony' },
  'nie dotyczy': { symbol: '–', cls: 'st-na', label: 'nie dotyczy' },
};

const ORDER: Record<ChecklistItem['status'], number> = { niespełniony: 0, spełniony: 1, 'nie dotyczy': 2 };

export function Checklist({ items, foundIds, activeId, onSelect }: ChecklistProps) {
  if (items.length === 0) return <p className="muted">Brak listy kontrolnej dla tego materiału.</p>;
  const sorted = [...items].sort((a, b) => ORDER[a.status] - ORDER[b.status]);

  return (
    <ol className="checklist">
      {sorted.map((item) => {
        const icon = ICON[item.status];
        return (
          <li key={item.id} className={`check ${item.id === activeId ? 'check-active' : ''}`}>
            <span className={`st ${icon.cls}`} title={icon.label} aria-label={icon.label}>
              {icon.symbol}
            </span>
            <div className="check-body">
              <div className="check-title">
                <span className="check-id">{item.id}</span> {item.name}
                <span className="muted small"> · waga {item.weight}</span>
              </div>
              <p className="check-reason">{item.reason}</p>
              <p className="check-basis small">
                <span className="muted">Podstawa prawna: </span>
                {item.basis}
              </p>
              {item.quote &&
                (foundIds.has(item.id) ? (
                  <button type="button" className="quote" onClick={() => onSelect(item.id)} title="Pokaż w tekście">
                    „{item.quote}”
                  </button>
                ) : (
                  <p className="quote quote-missing small">„{item.quote}” (cytatu nie znaleziono w tekście)</p>
                ))}
            </div>
          </li>
        );
      })}
    </ol>
  );
}
