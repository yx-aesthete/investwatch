import { formatDateTime, formatPercent } from '../risk';
import type { RecordSummary } from '../types';
import { Notice } from './Notice';
import { RiskBadge } from './RiskBadge';

interface RecordsTableProps {
  records: RecordSummary[];
  loading: boolean;
  error: string | null;
  selectedId: number | null;
  freshIds: ReadonlySet<number>;
  threshold: number;
  onSelect: (id: number) => void;
  onRetry: () => void;
}

function EntityFlag({ r }: { r: RecordSummary }) {
  if (!r.entity) return <span className="flag flag-none">nie rozpoznano</span>;
  if (r.entity.on_warning_list) return <span className="flag flag-warn">lista ostrzeżeń</span>;
  if (r.entity.in_register) return <span className="flag flag-ok">w rejestrze</span>;
  return <span className="flag flag-none">brak w rejestrze</span>;
}

export function RecordsTable({ records, loading, error, selectedId, freshIds, threshold, onSelect, onRetry }: RecordsTableProps) {
  return (
    <section className="card">
      <div className="card-head">
        <h2>Wykryte materiały</h2>
        <span className="muted">
          {loading ? 'Wczytywanie…' : `${records.length} rekordów`} · próg {threshold.toFixed(2)}
        </span>
      </div>
      {error && <Notice kind="error" action={{ label: 'Spróbuj ponownie', onClick: onRetry }}>{error}</Notice>}
      <div className="table-wrap">
        <table className="records">
          <thead>
            <tr>
              <th scope="col">Data</th>
              <th scope="col">Materiał</th>
              <th scope="col">Źródło</th>
              <th scope="col">Firma</th>
              <th scope="col">Moduł</th>
              <th scope="col" className="num">Wynik</th>
              <th scope="col">Ryzyko</th>
              <th scope="col">Status</th>
            </tr>
          </thead>
          <tbody>
            {records.map((r) => (
              <tr
                key={r.id}
                className={[r.id === selectedId ? 'selected' : '', freshIds.has(r.id) ? 'fresh' : ''].join(' ').trim() || undefined}
                onClick={() => onSelect(r.id)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    onSelect(r.id);
                  }
                }}
                tabIndex={0}
                aria-selected={r.id === selectedId}
              >
                <td className="nowrap" title={r.published_at ? 'data publikacji' : 'data zebrania (brak daty publikacji)'}>
                  {formatDateTime(r.published_at ?? r.collected_at)}
                </td>
                <td>
                  <div className="cell-title">{r.title}</div>
                  <div className="muted small">
                    {r.author}
                    {r.duplicate_of && <span className="pill pill-neutral" title={`prawie duplikat materiału nr ${r.duplicate_of.id}`}> duplikat</span>}
                  </div>
                </td>
                <td>{r.source}</td>
                <td>
                  <div className="small">{r.entity?.name ?? '—'}</div>
                  <EntityFlag r={r} />
                </td>
                <td>{r.module}</td>
                <td className="num">{formatPercent(r.score)}</td>
                <td>
                  <RiskBadge level={r.risk_level} />
                </td>
                <td className="nowrap">{r.status}</td>
              </tr>
            ))}
            {!loading && records.length === 0 && !error && (
              <tr>
                <td colSpan={8} className="empty">
                  Brak rekordów dla wybranych filtrów.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
