import { formatPercent } from '../risk';
import type { CollectorStats, RegistryStats } from '../types';
import { Notice } from './Notice';

interface CollectorStatsCardProps {
  data: CollectorStats | null;
  error: string | null;
  registry?: RegistryStats | null;
}

export function CollectorStatsCard({ data, error, registry }: CollectorStatsCardProps) {
  return (
    <section className="card collector-stats">
      <h2>Zbieranie treści</h2>
      {error && <Notice kind="error">Nie udało się wczytać statystyk kolektora. {error}</Notice>}
      {data && (
        <>
          <div className="metrics">
            <div className="metric">
              <span className="metric-value">{data.success_rate === null ? '—' : formatPercent(data.success_rate)}</span>
              <span className="metric-label">skuteczność</span>
            </div>
            <div className="metric">
              <span className="metric-value">{data.finished}</span>
              <span className="metric-label">pobrane</span>
            </div>
            <div className="metric">
              <span className="metric-value">{data.failed}</span>
              <span className="metric-label">nieudane</span>
            </div>
            <div className="metric">
              <span className="metric-value">{data.queued + data.started}</span>
              <span className="metric-label">w kolejce</span>
            </div>
          </div>
          {data.recent_failures.length > 0 && (
            <ul className="small failures">
              {data.recent_failures.map((f, i) => (
                <li key={`${i}`} title={f.error}>
                  {f.url}: {f.error || 'błąd bez opisu'}
                </li>
              ))}
            </ul>
          )}
        </>
      )}
      {registry && (
        <p className="small registry-line">
          <strong>Lista ostrzeżeń KNF:</strong>{' '}
          {registry.warnings_knf > 0
            ? `${registry.warnings_knf} podmiotów, pobrano ${registry.knf_fetched_at?.slice(0, 10) ?? '—'}`
            : 'brak importu (make registry)'}
          {registry.warnings_demo > 0 && <span className="muted"> · {registry.warnings_demo} demonstracyjne</span>}
        </p>
      )}
    </section>
  );
}
