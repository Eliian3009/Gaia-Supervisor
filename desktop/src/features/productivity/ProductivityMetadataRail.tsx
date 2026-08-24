interface MetadataField {
  label: string;
  value: string;
}

export interface ProductivityMetadataRailProps {
  testId: string;
  title: string;
  fields: MetadataField[];
  archived: boolean;
  localOnlyLabel?: string;
}

export function ProductivityMetadataRail({
  testId,
  title,
  fields,
  archived,
  localOnlyLabel = 'LOCAL SQLITE · OFFLINE ONLY',
}: ProductivityMetadataRailProps) {
  return (
    <aside
      className="productivity-metadata-rail"
      data-testid={testId}
      aria-label={`${title} metadata and audit`}
    >
      <div className="productivity-rail-header">
        <span className="productivity-rail-title">{title}</span>
        <span className={`productivity-status-pill ${archived ? 'archived' : 'active'}`}>
          {archived ? 'ARCHIVED' : 'ACTIVE'}
        </span>
      </div>

      <div className="productivity-rail-section">
        <span className="productivity-rail-section-label">METADATA</span>
        <dl className="productivity-metadata-list">
          {fields.map((field) => (
            <div key={field.label} className="productivity-metadata-row">
              <dt>{field.label}</dt>
              <dd>{field.value}</dd>
            </div>
          ))}
        </dl>
      </div>

      <div className="productivity-rail-section">
        <span className="productivity-rail-section-label">AUDIT</span>
        <p className="productivity-audit-note mono">
          {localOnlyLabel}
        </p>
        <p className="productivity-audit-note mono text-dim">
          No raw content logged to Trust audit rail.
        </p>
      </div>
    </aside>
  );
}
