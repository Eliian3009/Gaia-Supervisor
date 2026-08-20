export interface Trust0StatusWidgetProps {
  active: boolean;
  pendingDraftsCount?: number;
  mode?: 'strict' | 'permissive';
}

export function Trust0StatusWidget({
  active = true,
  pendingDraftsCount = 0,
  mode = 'strict',
}: Trust0StatusWidgetProps) {
  return (
    <div
      className="trust0-status-widget"
      data-testid="trust0-status-widget"
      role="status"
      aria-label="Trust=0 Status"
    >
      <div className="trust0-header">
        <div className={`trust0-led ${active ? 'active' : 'inactive'}`} aria-hidden="true" />
        <span className="trust0-title">Trust=0 Authority</span>
      </div>

      <div className="trust0-details">
        <div className="trust0-row">
          <span className="trust0-label">State:</span>
          <span className="trust0-val">{active ? 'Enforced' : 'Offline'}</span>
        </div>
        <div className="trust0-row">
          <span className="trust0-label">Mode:</span>
          <span className="trust0-val">{mode.toUpperCase()}</span>
        </div>
        <div className="trust0-row">
          <span className="trust0-label">Policy:</span>
          <span className="trust0-val">Zero Untrusted Sends</span>
        </div>
        {pendingDraftsCount > 0 && (
          <div className="trust0-row alert">
            <span className="trust0-label">Pending Drafts:</span>
            <span className="trust0-val">{pendingDraftsCount}</span>
          </div>
        )}
      </div>
    </div>
  );
}
