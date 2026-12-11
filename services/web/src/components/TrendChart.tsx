import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import type { TrendPoint } from '../types';
import { Notice } from './Notice';
import { RISK_COLORS } from './colors';

interface TrendChartProps {
  data: TrendPoint[] | null;
  loading: boolean;
  error: string | null;
  days: number;
}

const shortDate = (iso: string) => {
  const [, m, d] = iso.split('-');
  return d && m ? `${d}.${m}` : iso;
};

export function TrendChart({ data, loading, error, days }: TrendChartProps) {
  return (
    <section className="card">
      <div className="card-head">
        <h2>Trend wykrytych incydentów</h2>
        <span className="muted">ostatnie {days} dni, wg poziomu ryzyka</span>
      </div>
      {error && <Notice kind="error">Nie udało się wczytać trendu. {error}</Notice>}
      <div className="chart-box" aria-busy={loading}>
        {data && (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: -16 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--grid)" />
              <XAxis dataKey="date" tickFormatter={shortDate} tick={{ fontSize: 12 }} stroke="var(--muted)" />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} stroke="var(--muted)" />
              <Tooltip labelFormatter={(l) => `Dzień ${String(l)}`} cursor={{ fill: 'rgba(31,78,140,0.06)' }} />
              <Legend wrapperStyle={{ fontSize: 13 }} />
              <Bar dataKey="wysokie" name="wysokie" stackId="r" fill={RISK_COLORS.wysokie} isAnimationActive={false} />
              <Bar dataKey="średnie" name="średnie" stackId="r" fill={RISK_COLORS['średnie']} isAnimationActive={false} />
              <Bar dataKey="niskie" name="niskie" stackId="r" fill={RISK_COLORS.niskie} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        )}
        {!data && loading && <div className="chart-placeholder">Wczytywanie…</div>}
      </div>
    </section>
  );
}
