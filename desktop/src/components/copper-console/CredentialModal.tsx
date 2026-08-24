import React, { useState } from 'react';

export interface CredentialModalProps {
  providerId: string;
  providerName: string;
  onSave: (apiKey: string) => Promise<void>;
  onClose: () => void;
}

export function CredentialModal({
  providerId,
  providerName,
  onSave,
  onClose,
}: CredentialModalProps) {
  const [key, setKey] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!key.trim()) return;
    setIsSaving(true);
    setError(null);
    try {
      await onSave(key.trim());
      setKey('');
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div
      className="modal-backdrop"
      data-testid="credential-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="cred-modal-title"
    >
      <div className="copper-modal-card">
        <div className="modal-header">
          <h2 id="cred-modal-title" className="modal-title">
            Configure {providerName} API Key
          </h2>
          <button type="button" className="btn-close" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <p className="modal-desc">
              API keys are stored exclusively in the OS keychain / credential vault. Keys are never
              stored in browser memory, logs, or persistent SQLite files.
            </p>

            {error && <div className="modal-error-banner">{error}</div>}

            <div className="form-group">
              <label htmlFor="provider-api-key-input" className="form-label">
                API Key for {providerId}:
              </label>
              <input
                id="provider-api-key-input"
                type="password"
                className="copper-input"
                data-testid="provider-api-key-input"
                placeholder="Enter API key..."
                value={key}
                onChange={(e) => setKey(e.target.value)}
                autoFocus
                required
              />
            </div>
          </div>

          <div className="modal-footer">
            <button
              type="button"
              className="btn-copper-secondary"
              onClick={onClose}
              disabled={isSaving}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn-copper-primary"
              data-testid="save-credential-btn"
              disabled={isSaving || !key.trim()}
            >
              {isSaving ? 'Storing in Vault...' : 'Save to Keychain'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
