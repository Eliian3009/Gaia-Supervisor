import type { ReactNode } from 'react';

export interface ModuleCockpitLayoutProps {
  testId?: string;
  leftRail: ReactNode;
  centerCockpit: ReactNode;
  rightInspector?: ReactNode;
  className?: string;
  ariaLabel?: string;
}

export function ModuleCockpitLayout({
  testId = 'industrial-module-cockpit',
  leftRail,
  centerCockpit,
  rightInspector,
  className = '',
  ariaLabel = 'Cockpit industriel de module',
}: ModuleCockpitLayoutProps) {
  return (
    <div
      data-testid={testId}
      className={`industrial-module-cockpit ${className}`.trim()}
      role="group"
      aria-label={ariaLabel}
    >
      <div className="cockpit-zone-left">{leftRail}</div>
      <div className="cockpit-zone-center">{centerCockpit}</div>
      {rightInspector && <div className="cockpit-zone-right">{rightInspector}</div>}
    </div>
  );
}
