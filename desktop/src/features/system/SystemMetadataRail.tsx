interface MetadataField {
  label: string;
  value: string;
}

export interface SystemMetadataRailProps {
  testId: string;
  title: string;
  fields: MetadataField[];
  statusLabel: string;
  statusVariant?: 'active' | 'idle' | 'degraded' | 'critical' | 'indexed';
  localOnlyLabel?: string;
}

export function SystemMetadataRail({
  testId,
  title,
  fields,
  statusLabel,
  statusVariant = 'active',
  localOnlyLabel = 'TÉLÉMÉTRIE LOCALE · LECTURE SEULE',
}: SystemMetadataRailProps) {
  return (
    <aside
      className="system-metadata-rail knowledge-metadata-rail"
      data-testid={testId}
      aria-label={`${title} metadata and audit`}
    >
      <div className="knowledge-rail-header">
        <span className="knowledge-rail-title">{title}</span>
        <span className={`knowledge-status-pill ${statusVariant}`}>{statusLabel}</span>
      </div>

      <div className="knowledge-rail-section">
        <span className="knowledge-rail-section-label">TÉLÉMÉTRIE / DÉTAILS</span>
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
        <span className="knowledge-rail-section-label">SÉCURITÉ & AUDIT</span>
        <p className="knowledge-audit-note mono">{localOnlyLabel}</p>
        <p className="knowledge-audit-note mono text-dim">
          Données 100% locales. Aucune commande de mutation ni modification noyau.
        </p>
      </div>
    </aside>
  );
}
