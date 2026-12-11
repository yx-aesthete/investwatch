import { useMemo } from 'react';
import type { ChecklistItem } from '../types';
import { splitByQuotes } from './quotes';

interface HighlightedTextProps {
  text: string;
  items: ChecklistItem[];
  activeId: string | null;
  onMarkClick: (itemId: string) => void;
}

const MARK_CLASS: Record<ChecklistItem['status'], string> = {
  niespełniony: 'mark-fail',
  spełniony: 'mark-ok',
  'nie dotyczy': 'mark-na',
};

export function HighlightedText({ text, items, activeId, onMarkClick }: HighlightedTextProps) {
  const segments = useMemo(() => splitByQuotes(text, items), [text, items]);

  return (
    <div className="fulltext">
      {segments.map((s, i) =>
        s.itemId && s.status ? (
          <mark
            key={`${s.itemId}-${i}`}
            id={`quote-${s.itemId}`}
            className={`${MARK_CLASS[s.status]}${s.itemId === activeId ? ' mark-active' : ''}`}
            title={`Wymóg ${s.itemId}`}
            onClick={() => onMarkClick(s.itemId as string)}
          >
            {s.text}
            <sup>{s.itemId}</sup>
          </mark>
        ) : (
          <span key={`t-${i}`}>{s.text}</span>
        ),
      )}
    </div>
  );
}
