import { ConfirmationDraft } from '../../types';

export interface Trust0ConfirmationModalProps {
  draft: ConfirmationDraft;
  promptPreview: string;
  onConfirm: () => void;
  onDeny: () => void;
  isSubmitting?: boolean;
}

export function Trust0ConfirmationModal({
  draft,
  promptPreview,
  onConfirm,
  onDeny,
  isSubmitting = false,
}: Trust0ConfirmationModalProps) {
  return (
    <div
      className="modal-backdrop"
      data-testid="trust0-confirmation-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="trust0-modal-title"
    >
      <div className="copper-modal-card trust0-modal">
        <div className="modal-header">
          <div className="modal-title-wrap">
            <span className="modal-warning-icon">⚠️</span>
            <h2 id="trust0-modal-title" className="modal-title">
              Trust=0 Cloud Consent Required
            </h2>
          </div>
          <span className="badge-critical">EXTERNAL EGRESS</span>
        </div>

        <div className="modal-body">
          <p className="modal-alert-text">
            You are about to transmit prompt data to an external cloud provider (
            <strong className="text-copper-bright">{draft.provider}</strong>). Under Gaia-OS Trust=0 policy,
            cloud requests fail closed without single-use cryptographically bound authorization.
          </p>

          <div className="modal-detail-panel">
            <div className="detail-row">
              <span className="detail-label">Provider:</span>
              <span className="detail-val mono font-bold text-copper">{draft.provider}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Conversation:</span>
              <span className="detail-val mono">{draft.conversation_id}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Message SHA-256:</span>
              <span className="detail-val mono text-dim text-xs" title={draft.message_digest}>
                {draft.message_digest.substring(0, 16)}...{draft.message_digest.substring(48)}
              </span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Token ID:</span>
              <span className="detail-val mono text-xs">{draft.token.substring(0, 20)}...</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">TTL Expires:</span>
              <span className="detail-val text-xs text-muted">
                {new Date(draft.expires_at).toLocaleTimeString()}
              </span>
            </div>
          </div>

          <div className="modal-prompt-box">
            <div className="prompt-box-header">Prompt Preview:</div>
            <div className="prompt-box-content mono">
              {promptPreview.length > 300
                ? `${promptPreview.substring(0, 300)}...`
                : promptPreview}
            </div>
          </div>
        </div>

        <div className="modal-footer">
          <button
            type="button"
            className="btn-copper-secondary"
            data-testid="deny-send-btn"
            onClick={onDeny}
            disabled={isSubmitting}
          >
            Deny &amp; Abort
          </button>
          <button
            type="button"
            className="btn-copper-primary"
            data-testid="confirm-send-btn"
            onClick={onConfirm}
            disabled={isSubmitting}
          >
            {isSubmitting ? 'Verifying...' : 'Authorize Once & Send'}
          </button>
        </div>
      </div>
    </div>
  );
}
