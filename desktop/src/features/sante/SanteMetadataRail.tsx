interface MetadataField {
  label: string;
  value: string;
}

export interface SanteMetadataRailProps {
  testId: string;
  title: string;
  fields: MetadataField[];
  statusLabel: string;
  statusVariant?: 'active' | 'idle' | 'degraded' | 'critical' | 'indexed';
  localOnlyLabel?: string;
}

export function SanteMetadataRail({
  testId,
  title,
  fields,
  statusLabel,
  statusVariant = 'active',
  localOnlyLabel = 'HEALTH DIAGNOSTIC · SAFE GUIDANCE ONLY',
}: SanteMetadataRailProps) {
  return (
    <aside
      className="sante-metadata-rail knowledge-metadata-rail"
      data-testid={testId}
      aria-label={`${title} metadata and audit`}
    >
      <div className="knowledge-rail-header">
        <span className="knowledge-rail-title">{title}</span>
        <span className={`knowledge-status-pill ${statusVariant}`}>{statusLabel}</span>
      </div>

      <div className="knowledge-rail-section">
        <span className="knowledge-rail-section-label">DIAGNOSTIC / CONFORMITÉ</span>
        <dl className="knowledge-metadata-list">
          {fields.map((field) => (
            <div key={field.label} className="knowledge-metadata-row">
              <dt>{field.label}</dt>
              <dd>{field.value}</dd>
            </div>
          ))}
        </dl>
      </div>

      <div className="knowledge-rail-section">
        <span className="knowledge-rail-section-label">SÉCURITÉ & REMÉDIATION</span>
        <p className="knowledge-audit-note mono">{localOnlyLabel}</p>
        <p className="knowledge-audit-note mono text-dim">
          Conseils en lecture seule. Aucune réparation automatique ou commande shell exécutée.
        </p>
      </div>
    </aside>
  );
}
