import { useState, type FormEvent } from 'react';
import { errorMessage } from '../hooks/useApiData';
import { SOURCES, type Source } from '../types';
import { Notice } from './Notice';

interface AddUrlFormProps {
  onSubmit: (url: string, source: Source) => Promise<{ job_id: string }>;
}

type Result = { kind: 'success' | 'error'; text: string } | null;

function isHttpUrl(value: string): boolean {
  try {
    const u = new URL(value);
    return u.protocol === 'http:' || u.protocol === 'https:';
  } catch {
    return false;
  }
}

export function AddUrlForm({ onSubmit }: AddUrlFormProps) {
  const [url, setUrl] = useState('');
  const [source, setSource] = useState<Source>('www');
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Result>(null);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const trimmed = url.trim();
    if (!isHttpUrl(trimmed)) {
      setResult({ kind: 'error', text: 'Podaj pełny adres zaczynający się od http:// lub https://.' });
      return;
    }
    setBusy(true);
    setResult(null);
    try {
      const { job_id } = await onSubmit(trimmed, source);
      setResult({ kind: 'success', text: `Dodano do kolejki (zadanie ${job_id}). Wynik pojawi się w tabeli.` });
      setUrl('');
    } catch (err: unknown) {
      setResult({ kind: 'error', text: errorMessage(err) });
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card intake-card" onSubmit={submit}>
      <h2>Dodaj URL do monitoringu</h2>
      <div className="row">
        <input
          type="url"
          className="grow"
          placeholder="https://…"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          aria-label="Adres materiału"
          required
        />
        <select value={source} onChange={(e) => setSource(e.target.value as Source)} aria-label="Źródło">
          {SOURCES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <button type="submit" className="btn btn-primary" disabled={busy}>
          {busy ? 'Wysyłanie…' : 'Dodaj'}
        </button>
      </div>
      {result && <Notice kind={result.kind}>{result.text}</Notice>}
    </form>
  );
}
