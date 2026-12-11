import { useEffect, useState } from 'react';
import { api } from '../api';
import { DEFAULT_THRESHOLD, formatDateTime, formatPercent } from '../risk';
import { MODULE_NAMES, type Campaign, type ChecklistItem, type FullRecord } from '../types';
import { Notice } from './Notice';

/** Notatka do sprawy: jedna strona do akt (druk lub PDF z przeglądarki). Otwierana przez ?notatka=<id>. */
export function CaseReport({ id }: { id: number }) {
  const [record, setRecord] = useState<FullRecord | null>(null);
  const [campaign, setCampaign] = useState<Campaign | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    Promise.all([api.getRecord(id, DEFAULT_THRESHOLD), api.campaigns(DEFAULT_THRESHOLD).catch(() => [])])
      .then(([r, cs]) => {
        if (!alive) return;
        setRecord(r);
        setCampaign(cs.find((c) => c.records.some((m) => m.id === id)) ?? null);
      })
      .catch((e: unknown) => alive && setError(e instanceof Error ? e.message : String(e)));
    return () => {
      alive = false;
    };
  }, [id]);

  if (error) return <Notice kind="error">Nie udało się przygotować notatki. {error}</Notice>;
  if (!record) return <p className="muted report">Przygotowuję notatkę…</p>;

  const failed = record.checklist.filter((i) => i.status === 'niespełniony');
  const passed = record.checklist.filter((i) => i.status === 'spełniony');
  return (
    <article className="report">
      <div className="report-actions no-print">
        <button type="button" className="btn" onClick={() => window.print()}>
          Drukuj / zapisz jako PDF
        </button>
      </div>
      <header>
        <p className="muted small">InvestWatch · notatka analityczna nr {record.id} · {formatDateTime(new Date().toISOString())}</p>
        <h1>{record.title || record.url}</h1>
        <p>
          <strong>Wynik {formatPercent(record.score)}</strong> ({record.risk_level}) · {MODULE_NAMES[record.module]} ·{' '}
          {failed.length} z {record.checklist.length} wymogów niespełnionych · status sprawy: {record.status}
        </p>
      </header>
      <table className="report-meta">
        <tbody>
          <tr><th>Adres</th><td className="break">{record.url}</td></tr>
          <tr><th>Reklamujący</th><td>{record.author || '—'} ({record.source})</td></tr>
          <tr><th>Opublikowano</th><td>{record.published_at ? formatDateTime(record.published_at) : 'nieznana data'}</td></tr>
          <tr><th>Zebrano</th><td>{formatDateTime(record.collected_at)}</td></tr>
          <tr>
            <th>Podmiot</th>
            <td>
              {record.entity
                ? `${record.entity.name}: ${record.entity.in_register ? 'figuruje' : 'nie figuruje'} w rejestrze KNF, ${
                    record.entity.on_warning_list ? 'JEST na liście ostrzeżeń publicznych KNF' : 'nie ma na liście ostrzeżeń'
                  }`
                : 'nie rozpoznano podmiotu z rejestru KNF ani z listy ostrzeżeń'}
              {record.entity?.on_warning_list && record.entity.reason && <div className="small">{record.entity.reason}</div>}
              {record.entity?.on_warning_list && (
                <div className="muted small">
                  {record.entity.source === 'KNF'
                    ? `Źródło: lista ostrzeżeń publicznych KNF${record.entity.source_date ? `, pobrano ${record.entity.source_date.slice(0, 10)}` : ''}.`
                    : 'Źródło: dane demonstracyjne.'}
                </div>
              )}
            </td>
          </tr>
          {record.signals && record.signals.affiliate_links.length > 0 && (
            <tr><th>Linki partnerskie</th><td className="break">{record.signals.affiliate_links.join(', ')}</td></tr>
          )}
          <tr>
            <th>Zyski a ryzyko</th>
            <td>{record.proportion.gain_chars} zn. o zyskach, {record.proportion.risk_chars} zn. o ryzyku</td>
          </tr>
        </tbody>
      </table>

      {campaign && (
        <section>
          <h2>Kampania</h2>
          <p>
            Ten sam scenariusz u {campaign.authors.length} autorów ({campaign.sources.join(', ')}), od{' '}
            {campaign.first_seen?.slice(0, 10)} do {campaign.last_seen?.slice(0, 10)}. Powody połączenia: {campaign.reasons.join('; ')}.
          </p>
          {campaign.shared_phrases[0] && <blockquote>„{campaign.shared_phrases[0]}”</blockquote>}
          <p className="small">
            Materiały kampanii: {campaign.records.map((m) => `nr ${m.id} ${m.author || m.source} (${m.source})`).join(', ')}.
          </p>
        </section>
      )}

      <section>
        <h2>Stwierdzone naruszenia</h2>
        {failed.length === 0 ? <p>Nie stwierdzono naruszeń wymogów listy kontrolnej.</p> : <Items items={failed} />}
      </section>
      {passed.length > 0 && (
        <section>
          <h2>Wymogi spełnione</h2>
          <Items items={passed} neutral />
        </section>
      )}
      <footer className="muted small">
        Cytaty sprawdzono automatycznie: każdy występuje dosłownie w zebranym materiale. Ocena jest wsparciem dla analityka,
        nie rozstrzygnięciem nadzorczym.
      </footer>
    </article>
  );
}

function Items({ items, neutral = false }: { items: ChecklistItem[]; neutral?: boolean }) {
  return (
    <ol className="report-items">
      {items.map((i) => (
        <li key={i.id}>
          <strong>
            {i.id} {i.name}
          </strong>
          <div>{i.reason}</div>
          <div className="small">Podstawa: {i.basis}</div>
          {i.quote && <blockquote className={neutral ? 'quote-ok' : undefined}>„{i.quote}”</blockquote>}
        </li>
      ))}
    </ol>
  );
}
