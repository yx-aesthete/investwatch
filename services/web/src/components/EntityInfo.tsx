import type { Entity } from '../types';

export function EntityInfo({ entity }: { entity: Entity | null }) {
  if (!entity) {
    return (
      <dl className="entity">
        <dt>Firma</dt>
        <dd>nie rozpoznano firmy z rejestru KNF ani z listy ostrzeżeń</dd>
      </dl>
    );
  }
  return (
    <dl className="entity">
      <dt>Firma</dt>
      <dd>{entity.name}</dd>
      <dt>Rejestr KNF</dt>
      <dd>
        {entity.in_register ? (
          <span className="flag flag-ok">figuruje w rejestrze</span>
        ) : (
          <span className="flag flag-none">nie figuruje w rejestrze</span>
        )}
      </dd>
      <dt>Lista ostrzeżeń KNF</dt>
      <dd>
        {entity.on_warning_list ? (
          <>
            <span className="flag flag-warn">jest na liście ostrzeżeń publicznych</span>
            {entity.reason && <div className="small">{entity.reason}</div>}
            <div className="muted small">
              {entity.source === 'KNF'
                ? `źródło: lista ostrzeżeń KNF${entity.source_date ? `, pobrano ${entity.source_date.slice(0, 10)}` : ''}`
                : 'źródło: dane demonstracyjne'}
            </div>
          </>
        ) : (
          <span className="flag flag-ok">nie ma na liście</span>
        )}
      </dd>
    </dl>
  );
}
