export interface CRTScreenWidgetProps {
  title?: string;
  status?: string;
  children: React.ReactNode;
  variant?: 'amber' | 'phosphor' | 'copper';
}

export function CRTScreenWidget({
  title = 'CRT MONITOR',
  status = 'ONLINE',
  children,
  variant = 'copper',
}: CRTScreenWidgetProps) {
  return (
    <div
      className={`crt-screen-widget variant-${variant}`}
      data-testid="crt-screen-widget"
      role="region"
      aria-label={title}
    >
      <div className="crt-bezel">
        <div className="crt-screen-glass">
          <div className="crt-scanlines" aria-hidden="true" />
          <div className="crt-flicker-layer" aria-hidden="true" />
          <div className="crt-content">
            <div className="crt-header">
              <span className="crt-title">{title}</span>
              <span className="crt-status">{status}</span>
            </div>
            <div className="crt-body">{children}</div>
          </div>
        </div>
      </div>
    </div>
  );
}
