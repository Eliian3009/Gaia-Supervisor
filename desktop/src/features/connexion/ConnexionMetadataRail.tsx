interface MetadataField {
  label: string;
  value: string;
}

export interface ConnexionMetadataRailProps {
  testId: string;
  title: string;
  fields: MetadataField[];
  statusLabel: string;
  statusVariant?: 'active' | 'idle' | 'degraded' | 'critical' | 'indexed';
  localOnlyLabel?: string;
}

export function ConnexionMetadataRail({
  testId,
  title,
  fields,
  statusLabel,
  statusVariant = 'active',
  localOnlyLabel = 'ADAPTER CAPABILITY · READ-ONLY DISCOVERY',
}: ConnexionMetadataRailProps) {
  return (
    <aside
      className="connexion-metadata-rail knowledge-metadata-rail"
      data-testid={testId}
      aria-label={`${title} metadata and audit`}
    >
      <div className="knowledge-rail-header">
        <span className="knowledge-rail-title">{title}</span>
        <span className={`knowledge-status-pill ${statusVariant}`}>{statusLabel}</span>
      </div>

      <div className="knowledge-rail-section">
        <span className="knowledge-rail-section-label">CAPACITÉS MATÉRIELLES</span>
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
        <span className="knowledge-rail-section-label">SÉCURITÉ & RESTRICTIONS</span>
        <p className="knowledge-audit-note mono">{localOnlyLabel}</p>
        <p className="knowledge-audit-note mono text-dim">
          Contrôles de connexion, déconnexion et appairage désactivés (Trust=0). Découverte de l'état système uniquement.
        </p>
      </div>
    </aside>
  );
}
