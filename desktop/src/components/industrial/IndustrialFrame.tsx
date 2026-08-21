import type { ReactNode } from 'react';

export interface IndustrialFrameProps {
  testId?: string;
  title: string;
  subtitle?: string;
  serialBadge?: string;
  statusText?: string;
  children: ReactNode;
  className?: string;
  ariaLabel?: string;
}

export function IndustrialFrame({
  testId = 'industrial-frame',
  title,
  subtitle,
  serialBadge = 'GAIA-OS // COPPER-CHASSIS',
  statusText = 'ÉTAT : LOCAL SECURE',
  children,
  className = '',
  ariaLabel,
}: IndustrialFrameProps) {
  return (
    <div
      data-testid={testId}
      className={`industrial-copper-frame ${className}`.trim()}
      role="region"
      aria-label={ariaLabel || title}
    >
      {/* Decorative Continuous Hardware Fasteners */}
      <div className="screw-rivet screw-top-left" aria-hidden="true" />
      <div className="screw-rivet screw-top-right" aria-hidden="true" />
      <div className="screw-rivet screw-bottom-left" aria-hidden="true" />
      <div className="screw-rivet screw-bottom-right" aria-hidden="true" />

      {/* Industrial Console Masthead */}
      <div className="industrial-masthead">
        <div className="masthead-plate">
          <span className="plate-emboss">{title}</span>
          {subtitle && <span className="plate-sub">{subtitle}</span>}
        </div>
        <div className="masthead-serial">
          <span className="serial-pill">{serialBadge}</span>
          <span className="serial-status">{statusText}</span>
        </div>
      </div>

      {/* Chassis Body */}
      <div className="industrial-frame-body">
        {children}
      </div>
    </div>
  );
}
