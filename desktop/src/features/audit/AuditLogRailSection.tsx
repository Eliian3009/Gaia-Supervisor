import { AuditEntry } from '../../types';

export interface AuditLogRailSectionProps {
  entries: AuditEntry[];
  onRefresh?: () => void;
}

export function AuditLogRailSection({ entries, onRefresh }: AuditLogRailSectionProps) {
  const getActionBadgeClass = (action: string, outcome: string) => {
    if (outcome === 'denied') return 'badge-denied';
    if (outcome === 'allowed') return 'badge-allowed';
    if (action.includes('draft')) return 'badge-pending';
    return 'badge-neutral';
  };

  return (
    <div className="audit-log-rail-section" data-testid="audit-log-rail-section">
      <div className="section-title-wrap">
        <h3 className="section-title">SÉCURITÉ &amp; JOURNAL D'AUDIT</h3>
        {onRefresh && (
          <button
            type="button"
            className="btn-link-refresh"
            onClick={onRefresh}
            aria-label="Actualiser le journal d'audit"
          >
            ↻
          </button>
        )}
      </div>

      <div className="audit-entries-list">
        {entries.length === 0 ? (
          <div className="audit-empty-state">Aucun événement d'audit enregistré.</div>
        ) : (
          entries.map((entry) => (
            <div
              key={entry.id}
              className="audit-entry-item"
              data-testid="audit-entry-item"
            >
              <div className="audit-item-top">
                <span className={`audit-badge ${getActionBadgeClass(entry.action, entry.outcome)}`}>
                  {entry.action.replace(/_/g, ' ')}
                </span>
                <span className="audit-time">
                  {new Date(entry.timestamp).toLocaleTimeString()}
                </span>
              </div>

              <div className="audit-item-body">
                <div className="audit-row">
                  <span className="audit-key">Fournisseur :</span>
                  <span className="audit-val mono">{entry.provider}</span>
                </div>
                {entry.message_digest && (
                  <div className="audit-row">
                    <span className="audit-key">Empreinte :</span>
                    <span className="audit-val mono text-xs" title={entry.message_digest}>
                      {entry.message_digest.substring(0, 8)}...
                    </span>
                  </div>
                )}
                {entry.details && Object.keys(entry.details).length > 0 && (
                  <div className="audit-details-chips">
                    {Object.entries(entry.details).map(([k, v]) => (
                      <span key={k} className="audit-detail-chip" title={`${k}: ${v}`}>
                        {k}: {v}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
