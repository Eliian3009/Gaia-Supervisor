export function HubStage() {
  return (
    <div data-testid="hub-stage" className="hub-stage">
      <div className="stage-header">
        <h1 className="stage-title">Copper Console Command Center</h1>
        <p className="stage-desc">
          Universal command hub and system overview. Offline-first, Trust=0 architecture.
        </p>
      </div>

      <div className="copper-card">
        <h2 className="copper-card-title">Registered Modules</h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '13px' }}>
          • <strong>Hub</strong>: System command center &amp; quick actions (Active)<br />
          • <strong>Chat</strong>: Local &amp; Verified Cloud LLM interface (Trust=0 Guarded)
        </p>
      </div>

      <div className="copper-card">
        <h2 className="copper-card-title">Trust=0 Status</h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '13px' }}>
          Status: <strong>Enforced</strong> | Network: <strong>Local Loopback Only by Default</strong> | Secrets: <strong>Isolated</strong>
        </p>
      </div>
    </div>
  );
}
