import type { ReactNode } from 'react';

interface NoticeProps {
  kind: 'error' | 'info' | 'success';
  children: ReactNode;
  action?: { label: string; onClick: () => void };
}

export function Notice({ kind, children, action }: NoticeProps) {
  return (
    <div className={`notice notice-${kind}`} role={kind === 'error' ? 'alert' : 'status'}>
      <span>{children}</span>
      {action && (
        <button type="button" className="btn btn-small" onClick={action.onClick}>
          {action.label}
        </button>
      )}
    </div>
  );
}
