import type { ReactNode } from 'react';

export interface CRTPanelProps {
  testId?: string;
  title?: string;
  status?: string;
  children: ReactNode;
  headerAction?: ReactNode;
  variant?: 'copper' | 'amber' | 'emerald';
  className?: string;
  ariaLabel?: string;
}

export function CRTPanel({
  testId = 'industrial-crt-panel',
  title = 'ÉCRAN DE BORD',
  status = 'OPÉRATIONNEL · LOCAL',
  children,
  headerAction,
  variant = 'copper',
  className = '',
  ariaLabel,
}: CRTPanelProps) {
  return (
    <div
      data-testid={testId}
      className={`industrial-crt-panel variant-${variant} ${className}`.trim()}
      role="region"
      aria-label={ariaLabel || title}
    >
      <div className="crt-bezel">
        <div className="crt-screen-glass">
          <div className="crt-scanlines" aria-hidden="true" />
          <div className="crt-flicker-layer" aria-hidden="true" />
          <div className="crt-content">
            <div className="crt-header">
              <div className="crt-header-left">
                <span className="crt-title">{title}</span>
                {status && <span className="crt-status mono">{status}</span>}
              </div>
              {headerAction && <div className="crt-header-right">{headerAction}</div>}
            </div>
            <div className="crt-body">{children}</div>
          </div>
        </div>
      </div>
    </div>
  );
}
