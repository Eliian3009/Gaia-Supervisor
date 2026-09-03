import { useCallback, useEffect, useState } from 'react';
import { GitRepoStatus, MailConfigStatus } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import {
  IndustrialFrame,
  CRTPanel,
  ModuleCockpitLayout,
  ModuleInfoRail,
  OperationNotice,
} from '../../components/industrial';

export interface IntegrationsStageProps {
  onAuditLogUpdated?: () => void;
}

export function IntegrationsStage({ onAuditLogUpdated }: IntegrationsStageProps) {
  const backend = getTauriBackend();
  const [repoPath, setRepoPath] = useState('');
  const [repo, setRepo] = useState<GitRepoStatus | null>(null);
  const [mail, setMail] = useState<MailConfigStatus | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadMail = useCallback(async () => {
    try {
      setError(null);
      const m = await backend.mailConfigStatus();
      setMail(m);
      onAuditLogUpdated?.();
    } catch (err) {
      console.warn('Mail config indisponible:', err);
      setError(err instanceof Error ? err.message : String(err));
    }
  }, [backend, onAuditLogUpdated]);

  useEffect(() => {
    loadMail();
  }, [loadMail]);

  const checkRepo = async () => {
    if (!repoPath.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const r = await backend.githubRepoStatus(repoPath.trim());
      setRepo(r);
      onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="integrations-stage knowledge-stage" data-testid="integrations-stage">
      <IndustrialFrame
        testId="integrations-stage-frame"
        title="GAIA-OS · INTÉGRATIONS — GITHUB LOCAL & MAIL"
        subtitle="LECTURE SEULE · AUCUN ENVOI · AUCUN SECRET LU · TRUST=0"
        serialBadge="INT // OFFLINE-READ"
        statusText={busy ? 'MESURE...' : 'LOCAL'}
        ariaLabel="Intégrations Gaia"
      >
        <ModuleCockpitLayout
          testId="integrations-stage-cockpit"
          ariaLabel="Cockpit Intégrations"
          leftRail={
            <ModuleInfoRail
              testId="integrations-info-rail"
              title="INTÉGRATIONS"
              status={busy ? 'LECTURE…' : 'LOCAL'}
              summary="Contrôles en lecture seule pour les outils locaux. Aucun secret ni envoi automatique."
              facts={[
                { label: 'GITHUB', value: repo ? (repo.is_repo ? 'DÉTECTÉ' : 'INCONNU') : 'NON TESTÉ' },
                { label: 'MAIL', value: mail?.config_found ? 'CONFIGURÉ' : 'NON DISPONIBLE' },
              ]}
            />
          }
          centerCockpit={
            <CRTPanel testId="integrations-crt-panel" title="ÉTAT DES INTÉGRATIONS LOCALES">

              {error && (
                <OperationNotice
                  testId="integrations-error"
                  message={`Lecture impossible : ${error}`}
                  onRetry={repoPath.trim() ? checkRepo : loadMail}
                />
              )}

              <section data-testid="github-section" aria-label="Dépôt GitHub local">
                <h3 className="section-title mono">GITHUB — DÉPÔT LOCAL</h3>
                <label className="mono">
                  <span className="dim">CHEMIN DU DÉPÔT :</span>{' '}
                  <input
                    type="text"
                    data-testid="repo-path-input"
                    value={repoPath}
                    onChange={(e) => setRepoPath(e.target.value)}
                    placeholder="C:/Users/.../mon-depot"
                    className="copper-input integration-repo-input"
                  />
                </label>
                <button
                  type="button"
                  className="btn-action integration-repo-check"
                  data-testid="repo-check-button"
                  onClick={checkRepo}
                  disabled={busy || !repoPath.trim()}
                >
                  LIRE L'ÉTAT GIT (LECTURE SEULE)
                </button>

                {repo && !repo.is_repo && (
                  <p className="mono text-dim" data-testid="repo-not-repo">
                    Ce chemin n'est pas un dépôt git.
                  </p>
                )}
                {repo?.is_repo && (
                  <dl className="kv mono" data-testid="repo-status">
                    <dt>BRANCHE</dt><dd>{repo.branch ?? 'NON DISPONIBLE'}</dd>
                    <dt>AVANCE (à pousser)</dt>
                    <dd>{repo.ahead != null ? `${repo.ahead} commit(s)` : 'NON DISPONIBLE'}</dd>
                    <dt>RETARD (à tirer)</dt>
                    <dd>{repo.behind != null ? `${repo.behind} commit(s)` : 'NON DISPONIBLE'}</dd>
                  </dl>
                )}
              </section>

              <section data-testid="mail-section" aria-label="Configuration mail locale">
                <h3 className="section-title mono">MAIL — CONFIGURATION LOCALE</h3>
                {!mail ? (
                  <p className="mono text-dim">MESURE...</p>
                ) : mail.config_found ? (
                  <dl className="kv mono" data-testid="mail-found">
                    <dt>HÔTE IMAP</dt><dd>{mail.imap_host ?? 'NON DISPONIBLE'}</dd>
                    <dt>HÔTE SMTP</dt><dd>{mail.smtp_host ?? 'NON DISPONIBLE'}</dd>
                    <dt>SECRETS</dt><dd>{mail.secret_backend ?? '—'}</dd>
                  </dl>
                ) : (
                  <p className="mono text-dim" data-testid="mail-unavailable">
                    🚫 {mail.detail ?? 'NON DISPONIBLE'}
                  </p>
                )}
                <p className="mono text-dim">
                  Politique : aucun envoi, aucune connexion automatique,
                  aucun mot de passe lu. Les secrets restent au coffre système.
                </p>
              </section>

            </CRTPanel>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
