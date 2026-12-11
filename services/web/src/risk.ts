import type { RiskLevel } from './types';

export const DEFAULT_THRESHOLD = 0.5;

/** Ta sama reguła co w API: score >= próg → wysokie, >= próg/2 → średnie, inaczej niskie. */
export function riskFor(score: number, threshold: number): RiskLevel {
  if (score >= threshold) return 'wysokie';
  if (score >= threshold / 2) return 'średnie';
  return 'niskie';
}

export function formatDateTime(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString('pl-PL', { dateStyle: 'short', timeStyle: 'short' });
}

export function formatPercent(value: number): string {
  return `${Math.round(value * 100)}%`;
}
