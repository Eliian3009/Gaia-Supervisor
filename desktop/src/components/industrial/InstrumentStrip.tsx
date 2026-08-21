import type { ReactNode } from 'react';

export interface InstrumentStripItem {
  id: string;
  label: string;
  badge?: string;
  content: ReactNode;
  ariaLabel?: string;
  role?: string;
}

export interface InstrumentStripProps {
  testId?: string;
  items?: InstrumentStripItem[];
  children?: ReactNode;
  className?: string;
  ariaLabel?: string;
}

export function InstrumentStrip({
  testId = 'industrial-instrument-strip',
  items,
  children,
  className = '',
  ariaLabel = "Bandeau d'instruments de contrôle",
}: InstrumentStripProps) {
  return (
    <section
      data-testid={testId}
      className={`industrial-instrument-strip ${className}`.trim()}
      role="region"
      aria-label={ariaLabel}
    >
      {items &&
        items.map((item) => (
          <div
            key={item.id}
            className="instrument-panel"
            data-testid={`instrument-panel-${item.id}`}
            role={item.role || 'region'}
            aria-label={item.ariaLabel || item.label}
          >
            <div className="instrument-plate-header">
              <span className="instrument-label">{item.label}</span>
              {item.badge && <span className="signal-badge mono">{item.badge}</span>}
            </div>
            <div className="instrument-panel-body">{item.content}</div>
          </div>
        ))}
      {children}
    </section>
  );
}
