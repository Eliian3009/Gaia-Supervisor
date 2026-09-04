import type { ReactNode } from 'react';

export interface ModuleInfoRailProps {
  testId: string;
  title: string;
  status: string;
  summary: string;
  facts?: Array<{ label: string; value: string }>;
  footer?: ReactNode;
}

/** Compact context rail for modules that do not need a selectable item list. */
export function ModuleInfoRail({
  testId,
  title,
  status,
  summary,
  facts = [],
  footer,
}: ModuleInfoRailProps) {
  return (
    <aside className="module-info-rail" data-testid={testId} aria-label={title}>
      <div className="module-info-rail-header">
        <div className="control-rail-title-wrap">
          <span className="control-rail-led" aria-hidden="true" />
          <span className="control-rail-title">{title}</span>
        </div>
        <span className="knowledge-status-pill active">{status}</span>
      </div>
      <p className="module-info-rail-summary">{summary}</p>
      {facts.length > 0 && (
        <dl className="module-info-rail-facts">
          {facts.map((fact) => (
            <div key={fact.label}>
              <dt>{fact.label}</dt>
              <dd>{fact.value}</dd>
            </div>
          ))}
        </dl>
      )}
      <div className="module-info-rail-audit mono">
        <span>TRUST=0 · LOCAL</span>
        <span>AUCUN SECRET EXPOSÉ</span>
      </div>
      {footer && <div className="module-info-rail-footer">{footer}</div>}
    </aside>
  );
}
