import { useEffect, useMemo, useState } from 'react';
import { formatDateTime, formatPercent } from '../risk';
import { MODULE_NAMES, STATUSES, type Campaign, type FullRecord, type Status } from '../types';
import { Checklist } from './Checklist';
import { EntityInfo } from './EntityInfo';
import { HighlightedText } from './HighlightedText';
import { Notice } from './Notice';
import { ProportionBar } from './ProportionBar';
import { foundQuoteIds } from './quotes';
import { RiskBadge } from './RiskBadge';

interface RecordDetailProps {
  record: FullRecord | null;
  loading: boolean;
  error: string | null;
  saving: boolean;
  onStatusChange: (status: Status) => void;
  onClose: () => void;
  /** Kampania, do której należy materiał (ADR-006), i przejście do pozostałych materiałów kampanii. */
  campaign?: Campaign | null;
  onOpen?: (id: number) => void;
}

function CampaignNote({ campaign, currentId, onOpen }: { campaign: Campaign; currentId: number; onOpen?: (id: number) => void }) {
  const others = campaign.records.filter((r) => r.id !== currentId);
  return (
    <div className="campaign-note" role="note">
      <strong>Część kampanii{campaign.entity ? ` „${campaign.entity.name}”` : ''}:</strong> ten sam scenariusz u{' '}
      {campaign.authors.length} autorów ({campaign.sources.join(', ')}). Pozostałe materiały:
      <div className="campaign-members">
        {others.map((r) => (
          <button key={r.id} type="button" className="chip" onClick={() => onOpen?.(r.id)} title={r.title}>
            {r.author || r.source} · {r.source}
          </button>
        ))}
      </div>
    </div>
  );
}

/** Link tylko dla adresów http(s), żeby nie dało się wstrzyknąć np. javascript:. */
function SafeLink({ url }: { url: string }) {
  const safe = /^https?:\/\//i.test(url);
  return safe ? (
    <a href={url} target="_blank" rel="noopener noreferrer" className="break">
      {url}
    </a>
  ) : (
    <span className="break">{url}</span>
  );
}

function StatusSwitch({ value, saving, onChange }: { value: Status; saving: boolean; onChange: (s: Status) => void }) {
  return (
    <div className="segmented" role="group" aria-label="Status rekordu">
      {STATUSES.map((s) => (
        <button
          key={s}
          type="button"
          className={s === value ? 'seg seg-on' : 'seg'}
          aria-pressed={s === value}
          disabled={saving || s === value}
          onClick={() => onChange(s)}
        >
          {s}
        </button>
      ))}
    </div>
  );
}

function DetailBody({ record, saving, onStatusChange, onOpen }: { record: FullRecord; saving: boolean; onStatusChange: (s: Status) => void; onOpen?: (id: number) => void }) {
  const [activeId, setActiveId] = useState<string | null>(null);
  const found = useMemo(() => foundQuoteIds(record.text, record.checklist), [record.text, record.checklist]);

  const focusQuote = (itemId: string) => {
    setActiveId(itemId);
    document.getElementById(`quote-${itemId}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
  };

  const failed = record.checklist.filter((i) => i.status === 'niespełniony').length;

  return (
    <>
      <div className="detail-summary">
        <div className="score">
          <span className="score-value">{formatPercent(record.score)}</span>
          <span className="muted small">wynik</span>
        </div>
        <div className="detail-tags">
          <RiskBadge level={record.risk_level} />
          <span className="pill pill-neutral">{MODULE_NAMES[record.module]}</span>
          <span className="pill pill-neutral">{record.source}</span>
          <span className="muted small">
            {failed} z {record.checklist.length} wymogów niespełnionych
          </span>
          <a className="btn btn-small" href={`?notatka=${record.id}`} target="_blank" rel="noopener noreferrer">
            Notatka do sprawy
          </a>
        </div>
      </div>

      <dl className="meta">
        <dt>Adres</dt>
        <dd>
          <SafeLink url={record.url} />
        </dd>
        <dt>Reklamujący</dt>
        <dd>{record.author}</dd>
        <dt>Opublikowano</dt>
        <dd>{record.published_at ? formatDateTime(record.published_at) : 'brak daty w metadanych'}</dd>
        <dt>Zebrano</dt>
        <dd>{formatDateTime(record.collected_at)}</dd>
        {record.duplicate_of && (
          <>
            <dt>Prawie duplikat</dt>
            <dd>
              <button type="button" className="chip" onClick={() => onOpen?.(record.duplicate_of!.id)}>
                materiał nr {record.duplicate_of.id} · podobieństwo {formatPercent(record.duplicate_of.similarity)}
              </button>
            </dd>
          </>
        )}
        {record.signals && record.signals.hashtags.length > 0 && (
          <>
            <dt>Hasztagi</dt>
            <dd>{record.signals.hashtags.map((t) => `#${t}`).join(' ')}</dd>
          </>
        )}
        {record.signals && record.signals.affiliate_links.length > 0 && (
          <>
            <dt>Linki partnerskie</dt>
            <dd>
              {record.signals.affiliate_links.map((u) => (
                <div key={u}>
                  <SafeLink url={u} />
                </div>
              ))}
            </dd>
          </>
        )}
      </dl>
      <EntityInfo entity={record.entity} />

      <div className="detail-section">
        <h3>Status sprawy</h3>
        <StatusSwitch value={record.status} saving={saving} onChange={onStatusChange} />
      </div>

      <ProportionBar proportion={record.proportion} />

      <div className="detail-section">
        <h3>Lista kontrolna</h3>
        <Checklist items={record.checklist} foundIds={found} activeId={activeId} onSelect={focusQuote} />
      </div>

      <div className="detail-section">
        <h3>Pełny tekst materiału</h3>
        <p className="muted small">Podświetlone fragmenty to cytaty z listy kontrolnej (czerwone: naruszenie, zielone: spełniony wymóg).</p>
        <HighlightedText text={record.text} items={record.checklist} activeId={activeId} onMarkClick={setActiveId} />
      </div>
    </>
  );
}

export function RecordDetail({ record, loading, error, saving, onStatusChange, onClose, campaign, onOpen }: RecordDetailProps) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <aside
        className="drawer"
        role="dialog"
        aria-modal="true"
        aria-label="Szczegóły rekordu"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="drawer-head">
          <h2>{record ? record.title : 'Szczegóły rekordu'}</h2>
          <button type="button" className="btn btn-ghost" onClick={onClose} aria-label="Zamknij szczegóły">
            Zamknij ✕
          </button>
        </div>
        {error && <Notice kind="error">{error}</Notice>}
        {loading && !record && <p className="muted">Wczytywanie…</p>}
        {record && campaign && <CampaignNote campaign={campaign} currentId={record.id} onOpen={onOpen} />}
        {record && <DetailBody key={record.id} record={record} saving={saving} onStatusChange={onStatusChange} onOpen={onOpen} />}
      </aside>
    </div>
  );
}
