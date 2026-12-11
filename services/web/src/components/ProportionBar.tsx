import type { Proportion } from '../types';

interface Verdict {
  cls: string;
  text: string;
}

function verdictFor(p: Proportion): Verdict {
  if (p.gain_chars === 0 && p.risk_chars === 0) return { cls: 'risk-low', text: 'Brak treści o zyskach i ryzyku' };
  if (p.gain_chars === 0) return { cls: 'risk-low', text: 'Materiał nie eksponuje zysków' };
  if (p.risk_chars === 0) return { cls: 'risk-high', text: 'Brak jakiejkolwiek informacji o ryzyku' };
  const ratio = p.risk_chars / p.gain_chars;
  if (ratio < 0.5) return { cls: 'risk-high', text: 'Ryzyko wyraźnie pomniejszone' };
  if (ratio < 1) return { cls: 'risk-mid', text: 'Ryzyko słabiej wyeksponowane niż zyski' };
  return { cls: 'risk-low', text: 'Ryzyko co najmniej tak widoczne jak zyski' };
}

/** Wyróżnik: ile tekstu mówi o zyskach, a ile o ryzyku. */
export function ProportionBar({ proportion }: { proportion: Proportion }) {
  const { gain_chars: gain, risk_chars: risk } = proportion;
  const total = gain + risk;
  const gainPct = total === 0 ? 50 : (gain / total) * 100;
  const verdict = verdictFor(proportion);
  const perGain = gain === 0 ? null : Math.round((risk / gain) * 100);

  return (
    <div className="proportion">
      <div className="proportion-head">
        <h3>Zyski a ryzyko w tekście</h3>
        <span className={`badge ${verdict.cls}`}>{verdict.text}</span>
      </div>
      <div
        className="pbar"
        role="img"
        aria-label={`Tekst o zyskach: ${gain} znaków, tekst o ryzyku: ${risk} znaków`}
      >
        <div className="pbar-gain" style={{ width: `${gainPct}%` }}>
          {gainPct >= 18 && <span>zyski {gain} zn.</span>}
        </div>
        <div className="pbar-risk" style={{ width: `${100 - gainPct}%` }}>
          {100 - gainPct >= 18 && <span>ryzyko {risk} zn.</span>}
        </div>
        <div className="pbar-mid" aria-hidden="true" />
      </div>
      <p className="small muted">
        {perGain === null
          ? 'Brak tekstu o zyskach.'
          : `Na każde 100 znaków o zyskach przypada ${perGain} znaków o ryzyku. Kreska pośrodku to równowaga.`}
      </p>
    </div>
  );
}
