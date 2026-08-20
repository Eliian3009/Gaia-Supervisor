export function ChatStage() {
  return (
    <div data-testid="chat-stage" className="chat-stage">
      <div className="stage-header">
        <h1 className="stage-title">Offline &amp; Trust=0 Chat</h1>
        <p className="stage-desc">
          Ollama local default. External cloud providers require explicit cryptographic per-message confirmation.
        </p>
      </div>

      <div className="copper-card">
        <h2 className="copper-card-title">Active Provider</h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '13px' }}>
          Provider: <strong>Ollama (Local)</strong> | Status: <strong>Ready</strong> | Confirmation: <strong>Not required for local</strong>
        </p>
      </div>
    </div>
  );
}
