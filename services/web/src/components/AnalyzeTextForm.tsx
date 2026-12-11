import { useState, type FormEvent } from 'react';
import { errorMessage } from '../hooks/useApiData';
import { SOURCES, type AnalyzeTextInput, type FullRecord, type Source } from '../types';
import { Notice } from './Notice';

interface AnalyzeTextFormProps {
  onSubmit: (input: AnalyzeTextInput) => Promise<FullRecord>;
}

const MIN_CHARS = 20;

export function AnalyzeTextForm({ onSubmit }: AnalyzeTextFormProps) {
  const [text, setText] = useState('');
  const [author, setAuthor] = useState('');
  const [source, setSource] = useState<Source>('youtube');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (text.trim().length < MIN_CHARS) {
      setError(`Wklej co najmniej ${MIN_CHARS} znaków treści.`);
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await onSubmit({ text: text.trim(), author: author.trim(), source });
      setText('');
      setAuthor('');
    } catch (err: unknown) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card intake-card" onSubmit={submit}>
      <h2>Wklej treść lub transkrypt</h2>
      <textarea
        rows={3}
        placeholder="Treść posta, opis filmu albo transkrypt…"
        value={text}
        onChange={(e) => setText(e.target.value)}
        aria-label="Treść materiału"
      />
      <div className="row">
        <input
          className="grow"
          placeholder="Reklamujący (profil, kanał)"
          value={author}
          onChange={(e) => setAuthor(e.target.value)}
          aria-label="Reklamujący"
        />
        <select value={source} onChange={(e) => setSource(e.target.value as Source)} aria-label="Źródło">
          {SOURCES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <button type="submit" className="btn btn-primary" disabled={busy}>
          {busy ? 'Analiza…' : 'Analizuj'}
        </button>
      </div>
      {error && <Notice kind="error">{error}</Notice>}
    </form>
  );
}
