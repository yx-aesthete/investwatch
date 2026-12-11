import { MODULES, MODULE_NAMES, RISK_LEVELS, SOURCES, STATUSES, type Filters } from '../types';

interface FiltersBarProps {
  value: Filters;
  onChange: (next: Filters) => void;
  onReset: () => void;
}

interface SelectFieldProps {
  label: string;
  value: string;
  options: readonly string[];
  labels?: Record<string, string>;
  onChange: (value: string) => void;
}

function SelectField({ label, value, options, labels, onChange }: SelectFieldProps) {
  return (
    <label className="field">
      <span>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="">wszystkie</option>
        {options.map((o) => (
          <option key={o} value={o}>
            {labels?.[o] ?? o}
          </option>
        ))}
      </select>
    </label>
  );
}

export function FiltersBar({ value, onChange, onReset }: FiltersBarProps) {
  const set = <K extends keyof Filters>(key: K, v: Filters[K]) => onChange({ ...value, [key]: v });

  return (
    <div className="card filters" role="search">
      <label className="field">
        <span>Data od</span>
        <input type="date" value={value.from} max={value.to || undefined} onChange={(e) => set('from', e.target.value)} />
      </label>
      <label className="field">
        <span>Data do</span>
        <input type="date" value={value.to} min={value.from || undefined} onChange={(e) => set('to', e.target.value)} />
      </label>
      <SelectField label="Źródło" value={value.source} options={SOURCES} onChange={(v) => set('source', v as Filters['source'])} />
      <SelectField label="Poziom ryzyka" value={value.risk} options={RISK_LEVELS} onChange={(v) => set('risk', v as Filters['risk'])} />
      <SelectField
        label="Moduł"
        value={value.module}
        options={MODULES}
        labels={MODULE_NAMES}
        onChange={(v) => set('module', v as Filters['module'])}
      />
      <SelectField label="Status" value={value.status} options={STATUSES} onChange={(v) => set('status', v as Filters['status'])} />
      <button type="button" className="btn btn-ghost filters-reset" onClick={onReset}>
        Wyczyść filtry
      </button>
    </div>
  );
}
