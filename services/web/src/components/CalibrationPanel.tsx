import { CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { formatPercent } from '../risk';
import { MODULE_NAMES, type Calibration, type ModuleId } from '../types';
import { ACCENT, NEUTRAL } from './colors';
import { Notice } from './Notice';

interface CalibrationPanelProps {
  threshold: number;
  onThresholdChange: (value: number) => void;
  module: ModuleId | '';
  data: Calibration | null;
  loading: boolean;
  error: string | null;
}

function Cell({ label, value, hint }: { label: string; value: number | string; hint: string }) {
  return (
    <div className="cm-cell" title={hint}>
      <span className="cm-label">{label}</span>
      <span className="cm-value">{value}</span>
    </div>
  );
}

export function CalibrationPanel({ threshold, onThresholdChange, module, data, loading, error }: CalibrationPanelProps) {
  return (
    <section className="card calibration">
      <h2>Kalibracja progu</h2>
      <p className="muted small">
        Próg decyduje, od jakiego wyniku materiał ma ryzyko „wysokie”. Ten sam próg przelicza tabelę i trend.
        Zbiory uczący i deweloperski (na nich stroiliśmy reguły){module ? `, ${MODULE_NAMES[module]}` : ', wszystkie moduły'}.
        Na czterech ślepych zbiorach od osobnych autorów F1 wynosi 0,72–0,77.
      </p>
      <label className="slider">
        <span>
          Próg: <strong>{threshold.toFixed(2)}</strong>
        </span>
        <input
          type="range"
          min={0}
          max={1}
          step={0.05}
          value={threshold}
          onChange={(e) => onThresholdChange(Number(e.target.value))}
          aria-label="Próg ryzyka"
        />
        <span className="slider-scale muted small">
          <span>0</span>
          <span>0,5</span>
          <span>1</span>
        </span>
      </label>

      {error && <Notice kind="error">Nie udało się wczytać kalibracji. {error}</Notice>}

      {data && (
        <div aria-busy={loading}>
          <div className="metrics">
            <div className="metric">
              <span className="metric-value">{formatPercent(data.precision)}</span>
              <span className="metric-label">precyzja</span>
              <span className="muted small">ile alarmów jest trafnych</span>
            </div>
            <div className="metric">
              <span className="metric-value">{formatPercent(data.recall)}</span>
              <span className="metric-label">pełność</span>
              <span className="muted small">ile naruszeń wykrywamy</span>
            </div>
          </div>
          <div className="cm" role="table" aria-label="Macierz pomyłek">
            <Cell label="TP" value={data.tp} hint="Naruszenie i alarm (trafienie)" />
            <Cell label="FP" value={data.fp} hint="Alarm bez naruszenia (fałszywy alarm)" />
            <Cell label="FN" value={data.fn} hint="Naruszenie bez alarmu (przeoczenie)" />
            <Cell label="TN" value={data.tn} hint="Brak naruszenia i brak alarmu" />
          </div>
          <h3 className="small-head">Precyzja i pełność w zależności od progu</h3>
          <div className="chart-box chart-small">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.curve} margin={{ top: 20, right: 12, bottom: 0, left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
                <XAxis dataKey="threshold" type="number" domain={[0, 1]} ticks={[0, 0.25, 0.5, 0.75, 1]} tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 1]} tickFormatter={(v: number) => formatPercent(v)} tick={{ fontSize: 11 }} />
                <Tooltip
                  formatter={(v: number) => formatPercent(v)}
                  labelFormatter={(l) => `próg ${Number(l).toFixed(2)}`}
                />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <ReferenceLine x={threshold} stroke="#222" strokeDasharray="4 3" label={{ value: 'bieżący', position: 'top', fontSize: 11 }} />
                <Line type="monotone" dataKey="precision" name="precyzja" stroke={ACCENT} strokeWidth={2} dot={false} isAnimationActive={false} />
                <Line type="monotone" dataKey="recall" name="pełność" stroke={NEUTRAL} strokeWidth={2} strokeDasharray="6 3" dot={false} isAnimationActive={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
      {!data && loading && <p className="muted">Wczytywanie…</p>}
    </section>
  );
}
