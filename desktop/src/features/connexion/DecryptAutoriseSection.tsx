import { useState } from 'react';
import {
  ConfirmationDecision,
  ConfirmationDraft,
  DecryptPreview,
  DecryptResult,
} from '../../types';
import { getTauriBackend } from '../../services/tauri';

export interface DecryptAutoriseSectionProps {
  onAuditLogUpdated?: () => void;
}

/**
 * Déchiffrement autorisé — clé préexistante au coffre uniquement.
 * Aucun cracking, aucun contournement. Échec fermé sur tout refus.
 */
export function DecryptAutoriseSection({ onAuditLogUpdated }: DecryptAutoriseSectionProps) {
  const backend = getTauriBackend();
  const [filePath, setFilePath] = useState('');
  const [destPath, setDestPath] = useState('');
  const [preview, setPreview] = useState<DecryptPreview | null>(null);
  const [draft, setDraft] = useState<ConfirmationDraft | null>(null);
  const [result, setResult] = useState<DecryptResult | null>(null);
  const [busy, setBusy] = useState(false);

  const doPreview = async () => {
    setPreview(null);
    setDraft(null);
    setResult(null);
    if (!filePath.trim() || !destPath.trim()) return;
    setBusy(true);
    try {
      const p = await backend.previewAuthorizedDecrypt({
        file_path: filePath.trim(),
        destination_path: destPath.trim(),
      });
      setPreview(p);
      onAuditLogUpdated?.();
    } finally {
      setBusy(false);
    }
  };

  const doDraft = async () => {
    if (!preview?.is_confirmable) return;
    setBusy(true);
    try {
      const d = await backend.requestAuthorizedDecryptDraft(`decrypt-local-${Date.now()}`, {
        file_path: preview.file_path,
        destination_path: preview.destination_path,
      });
      setDraft(d);
      onAuditLogUpdated?.();
    } catch (err) {
      setPreview({ ...preview, is_confirmable: false, refusal_reason: String(err instanceof Error ? err.message : err) });
    } finally {
      setBusy(false);
    }
  };

  const doConfirm = async () => {
    if (!preview || !draft) return;
    setBusy(true);
    try {
      const decision: ConfirmationDecision = {
        token: draft.token,
        conversation_id: draft.conversation_id,
        provider: draft.provider,
        message_digest: draft.message_digest,
        confirmed: true,
      };
      const r = await backend.confirmAuthorizedDecrypt(decision, {
        file_path: preview.file_path,
        destination_path: preview.destination_path,
      });
      setResult(r);
      onAuditLogUpdated?.();
    } finally {
      setBusy(false);
    }
  };

  return (
    <section data-testid="decrypt-autorise-section" aria-label="Déchiffrement autorisé">
      <h3 className="section-title mono">DÉCHIFFREMENT AUTORISÉ (CLÉ PRÉEXISTANTE)</h3>
      <p className="mono text-dim">
        Uniquement si une clé autorisée existe déjà dans le coffre système.
        Aucun cracking, aucune récupération de mot de passe.
      </p>

      <div className="mono" style={{ display: 'grid', gap: '0.4rem', margin: '0.6rem 0' }}>
        <label>
          <span className="dim">FICHIER CHIFFRÉ :</span>{' '}
          <input
            type="text"
            data-testid="decrypt-file-input"
            value={filePath}
            onChange={(e) => setFilePath(e.target.value)}
            placeholder="C:/chemin/vers/fichier.age"
            style={{ width: '60%' }}
          />
        </label>
        <label>
          <span className="dim">DESTINATION :</span>{' '}
          <input
            type="text"
            data-testid="decrypt-dest-input"
            value={destPath}
            onChange={(e) => setDestPath(e.target.value)}
            placeholder="C:/chemin/vers/sortie.dec"
            style={{ width: '60%' }}
          />
        </label>
        <button
          type="button"
          className="btn-action"
          data-testid="decrypt-preview-button"
          onClick={doPreview}
          disabled={busy || !filePath.trim() || !destPath.trim()}
        >
          APERÇU (FICHIER · ALGO · DESTINATION)
        </button>
      </div>

      {preview && (
        <dl className="kv mono" data-testid="decrypt-preview-panel">
          <dt>ALGORITHME</dt>
          <dd>{preview.algorithm ?? 'NON DISPONIBLE'}</dd>
          <dt>TAILLE</dt>
          <dd>{preview.file_size_bytes != null ? `${preview.file_size_bytes} octets` : 'NON DISPONIBLE'}</dd>
          <dt>CLÉ AU COFFRE</dt>
          <dd>{preview.key_reference_present ? 'OUI' : 'NON'}</dd>
        </dl>
      )}

      {preview && !preview.is_confirmable && (
        <div className="mono" role="alert" data-testid="decrypt-refusal-banner" style={{ color: '#ff6b5e' }}>
          🚫 REFUS : {preview.refusal_reason ?? 'Action non confirmable'}
        </div>
      )}

      {preview?.is_confirmable && !draft && (
        <button
          type="button"
          className="btn-action"
          data-testid="decrypt-draft-button"
          onClick={doDraft}
          disabled={busy}
        >
          DEMANDER JETON TRUST=0
        </button>
      )}

      {draft && !result && (
        <div data-testid="decrypt-confirm-panel">
          <p className="mono text-dim">
            Jeton à usage unique émis pour ce fichier vers cette destination exacte.
          </p>
          <button
            type="button"
            className="btn-action"
            data-testid="decrypt-confirm-button"
            onClick={doConfirm}
            disabled={busy}
          >
            CONFIRMER LE DÉCHIFFREMENT
          </button>
        </div>
      )}

      {result && result.success && (
        <div className="mono" role="status" data-testid="decrypt-success-banner">
          ✔ DÉCHIFFRÉ VERS {result.output_path}
        </div>
      )}
      {result && !result.success && (
        <div className="mono" role="alert" data-testid="decrypt-failure-banner" style={{ color: '#ff6b5e' }}>
          🚫 {result.refusal_reason ?? 'Échec du déchiffrement'}
        </div>
      )}
    </section>
  );
}
