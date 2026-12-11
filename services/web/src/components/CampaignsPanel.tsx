import { formatPercent } from '../risk';
import type { Campaign } from '../types';
import { Notice } from './Notice';
import { RiskBadge } from './RiskBadge';

interface CampaignsPanelProps {
  data: Campaign[] | null;
  loading: boolean;
  error: string | null;
  onOpen: (id: number) => void;
}

const day = (iso: string | null) => (iso ? iso.slice(0, 10) : '—');

function CampaignCard({ c, onOpen }: { c: Campaign; onOpen: (id: number) => void }) {
  const title = c.entity?.name ?? `Kampania ${c.id}`;
  return (
    <article className="campaign">
      <header className="campaign-head">
        <h3>{title}</h3>
        <RiskBadge level={c.risk_level} />
      </header>
      <p className="muted small">
        {c.authors.length} autorów · {c.sources.join(', ')} · {day(c.first_seen)} → {day(c.last_seen)} · najwyższy wynik{' '}
        {formatPercent(c.max_score)}
        {c.entity?.on_warning_list && <strong className="warn-tag"> · na liście ostrzeżeń KNF</strong>}
      </p>
      {c.shared_phrases.length > 0 && (
        <div className="campaign-phrases">
          <span className="muted small">Wspólny scenariusz (cytat z materiału):</span>
          {c.shared_phrases.map((p) => (
            <blockquote key={p}>„{p}”</blockquote>
          ))}
        </div>
      )}
      <ul className="campaign-reasons small">
        {c.reasons.map((r) => (
          <li key={r}>{r}</li>
        ))}
      </ul>
      <div className="campaign-members">
        {c.records.map((r) => (
          <button key={r.id} type="button" className="chip" onClick={() => onOpen(r.id)} title={r.title}>
            {r.author || r.source} · {r.source}
          </button>
        ))}
      </div>
    </article>
  );
}

export function CampaignsPanel({ data, loading, error, onOpen }: CampaignsPanelProps) {
  return (
    <section className="card campaigns" aria-busy={loading}>
      <div className="card-head">
        <h2>Kampanie</h2>
        <span className="muted">ten sam scenariusz u wielu autorów, z ostatnich 90 dni</span>
      </div>
      {error && <Notice kind="error">Nie udało się wczytać kampanii. {error}</Notice>}
      {data && data.length === 0 && (
        <p className="muted small">Brak skoordynowanych materiałów: każdy scenariusz występuje u jednego autora.</p>
      )}
      {data && data.length > 0 && (
        <div className="campaign-list">
          {data.map((c) => (
            <CampaignCard key={c.id} c={c} onOpen={onOpen} />
          ))}
        </div>
      )}
    </section>
  );
}
