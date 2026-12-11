import type { RiskLevel } from '../types';

const CLASS: Record<RiskLevel, string> = { wysokie: 'risk-high', średnie: 'risk-mid', niskie: 'risk-low' };

export function RiskBadge({ level }: { level: RiskLevel }) {
  return <span className={`badge ${CLASS[level]}`}>{level}</span>;
}

export function riskClass(level: RiskLevel): string {
  return CLASS[level];
}
