import type { RiskLevel } from '../types';

// Kolory ryzyka używane tylko dla poziomów ryzyka (spójne z styles.css).
export const RISK_COLORS: Record<RiskLevel, string> = {
  wysokie: '#c0392b',
  średnie: '#e08a00',
  niskie: '#2e7d4f',
};

export const ACCENT = '#1f4e8c';
export const NEUTRAL = '#6b7785';
