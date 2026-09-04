interface MetadataField {
  label: string;
  value: string;
}

export interface ReseauMetadataRailProps {
  testId: string;
  title: string;
  fields: MetadataField[];
  statusLabel: string;
  statusVariant?: 'active' | 'idle' | 'degraded' | 'critical' | 'indexed';
  localOnlyLabel?: string;
}

export function ReseauMetadataRail({
  testId,
  title,
  fields,
  statusLabel,
  statusVariant = 'active',
  localOnlyLabel = 'DÉCOUVERTE RÉSEAU LOCALE · LECTURE SEULE',
}: ReseauMetadataRailProps) {
  return (
    <aside
      className="reseau-metadata-rail knowledge-metadata-rail"
      data-testid={testId}
      aria-label={`${title} metadata and audit`}
    >
      <div className="knowledge-rail-header">
        <span className="knowledge-rail-title">{title}</span>
        <span className={`knowledge-status-pill ${statusVariant}`}>{statusLabel}</span>
      </div>

      <div className="knowledge-rail-section">
        <span className="knowledge-rail-section-label">INTERFACES & ROUTAGE</span>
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
          Données 100% locales en lecture seule. Aucune modification d'adresse, proxy, pare-feu ou capture de paquets.
        </p>
      </div>
    </aside>
  );
}
