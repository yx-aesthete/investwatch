interface HeaderProps {
  connected: boolean;
  mock: boolean;
  /** Wersja demonstracyjna na zapisanych wynikach: data zapisu zamiast wskaźnika alertów na żywo. */
  snapshotDate?: string | null;
}

export function Header({ connected, mock, snapshotDate }: HeaderProps) {
  return (
    <header className="header">
      <div className="brand">
        <span className="brand-mark" aria-hidden="true">IW</span>
        <div>
          <h1>InvestWatch</h1>
          <p className="muted">Monitoring reklam finansowych · prototyp dla UKNF</p>
        </div>
      </div>
      <div className="header-meta">
        {mock && <span className="pill pill-neutral" title="Dane przykładowe, bez backendu">Dane przykładowe</span>}
        {snapshotDate ? (
          <>
            <span
              className="pill pill-neutral"
              title="Prawdziwe wyniki silnika zapisane z działającego systemu; analiza nowych treści działa w pełnej wersji on-premise"
            >
              Wersja demonstracyjna · zapis z {snapshotDate}
            </span>
            <a className="btn btn-small" href="demo/investwatch-demo.mp4" target="_blank" rel="noopener noreferrer">
              Film demo (87 s)
            </a>
          </>
        ) : (
          <span className={`live ${connected ? 'live-on' : 'live-off'}`} role="status">
            <span className="live-dot" aria-hidden="true" />
            {connected ? 'Alerty na żywo: połączono' : 'Alerty na żywo: brak połączenia'}
          </span>
        )}
      </div>
    </header>
  );
}
