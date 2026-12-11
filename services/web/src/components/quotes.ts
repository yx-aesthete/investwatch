import type { ChecklistItem } from '../types';

export interface Segment {
  text: string;
  itemId: string | null;
  status: ChecklistItem['status'] | null;
}

interface Span {
  start: number;
  end: number;
  item: ChecklistItem;
}

function locate(text: string, quote: string): number {
  const exact = text.indexOf(quote);
  return exact >= 0 ? exact : text.toLowerCase().indexOf(quote.toLowerCase());
}

/** Identyfikatory wymogów, których cytat występuje w tekście. */
export function foundQuoteIds(text: string, items: ChecklistItem[]): Set<string> {
  return new Set(items.filter((i) => i.quote && locate(text, i.quote) >= 0).map((i) => i.id));
}

/** Dzieli tekst na fragmenty; fragment z cytatem wskazuje wymóg. Nakładające się cytaty: wygrywa pierwszy. */
export function splitByQuotes(text: string, items: ChecklistItem[]): Segment[] {
  const spans: Span[] = items
    .filter((i): i is ChecklistItem & { quote: string } => Boolean(i.quote))
    .map((item) => {
      const start = locate(text, item.quote);
      return { start, end: start + item.quote.length, item };
    })
    .filter((s) => s.start >= 0)
    .sort((a, b) => a.start - b.start);

  const segments: Segment[] = [];
  let cursor = 0;
  spans.forEach((s) => {
    if (s.start < cursor) return;
    if (s.start > cursor) segments.push({ text: text.slice(cursor, s.start), itemId: null, status: null });
    segments.push({ text: text.slice(s.start, s.end), itemId: s.item.id, status: s.item.status });
    cursor = s.end;
  });
  if (cursor < text.length) segments.push({ text: text.slice(cursor), itemId: null, status: null });
  return segments;
}
