interface MetadataField {
  label: string;
  value: string;
}

export interface KnowledgeMetadataRailProps {
  testId: string;
  title: string;
  fields: MetadataField[];
  statusLabel: string;
  statusVariant?: 'active' | 'idle' | 'indexed';
  localOnlyLabel?: string;
}

export function KnowledgeMetadataRail({
  testId,
  title,
  fields,
  statusLabel,
  statusVariant = 'active',
  localOnlyLabel = 'ESPACE LOCAL · HORS LIGNE UNIQUEMENT',
}: KnowledgeMetadataRailProps) {
  return (
    <aside
      className="knowledge-metadata-rail"
      data-testid={testId}
      aria-label={`${title} métadonnées et audit`}
    >
      <div className="knowledge-rail-header">
        <span className="knowledge-rail-title">{title}</span>
        <span className={`knowledge-status-pill ${statusVariant}`}>{statusLabel}</span>
      </div>

      <div className="knowledge-rail-section">
        <span className="knowledge-rail-section-label">MÉTADONNÉES</span>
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
        <span className="knowledge-rail-section-label">AUDIT</span>
        <p className="knowledge-audit-note mono">{localOnlyLabel}</p>
        <p className="knowledge-audit-note mono text-dim">
          Aucun contenu brut dans le journal Trust.
        </p>
      </div>
    </aside>
  );
}
