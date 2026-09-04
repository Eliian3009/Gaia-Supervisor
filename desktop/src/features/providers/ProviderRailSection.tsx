import { useState } from 'react';
import { ProviderStatus } from '../../types';
import { CredentialModal } from '../../components/copper-console/CredentialModal';

export interface ProviderRailSectionProps {
  providers: ProviderStatus[];
  onSetCredential: (provider: string, apiKey: string) => Promise<void>;
  onDeleteCredential: (provider: string) => Promise<void>;
}

export function ProviderRailSection({
  providers,
  onSetCredential,
  onDeleteCredential,
}: ProviderRailSectionProps) {
  const [configuringProvider, setConfiguringProvider] = useState<ProviderStatus | null>(null);

  return (
    <div className="provider-rail-section" data-testid="provider-rail-section">
      <div className="section-title-wrap">
        <h3 className="section-title">FOURNISSEURS &amp; COFFRE</h3>
      </div>

      <div className="provider-list">
        {providers.map((p) => (
          <div
            key={p.id}
            className={`provider-card ${p.enabled ? 'enabled' : 'disabled'}`}
            data-testid={`provider-status-${p.id}`}
          >
            <div className="provider-card-header">
              <span className="provider-name">{p.name}</span>
              <span className={`provider-status-badge ${p.requires_confirmation ? 'badge-cloud' : 'badge-local'}`}>
                {p.requires_confirmation ? 'Trust=0 Cloud' : 'Local Loopback'}
              </span>
            </div>

            <div className="provider-meta">
              <div className="meta-row">
                  <span className="meta-label">État :</span>
                <span className="meta-val">
                  {p.id === 'ollama'
                    ? 'Prêt (local)'
                    : p.has_key
                    ? 'Configuré (actif)'
                    : 'Aucune clé (désactivé)'}
                </span>
              </div>
              <div className="meta-row">
                  <span className="meta-label">Consentement :</span>
                <span className="meta-val">
                  {p.requires_confirmation ? 'Jeton par message' : 'Automatique'}
                </span>
              </div>
            </div>

            {p.id !== 'ollama' && (
              <div className="provider-actions">
                <button
                  type="button"
                  className="btn-xs btn-copper-secondary"
                  data-testid={`configure-key-btn-${p.id}`}
                  onClick={() => setConfiguringProvider(p)}
                >
                  {p.has_key ? 'Modifier la clé' : 'Définir la clé'}
                </button>

                {p.has_key && (
                  <button
                    type="button"
                    className="btn-xs btn-copper-danger"
                    data-testid={`delete-key-btn-${p.id}`}
                    onClick={() => onDeleteCredential(p.id)}
                  >
                    Supprimer
                  </button>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {configuringProvider && (
        <CredentialModal
          providerId={configuringProvider.id}
          providerName={configuringProvider.name}
          onSave={(key) => onSetCredential(configuringProvider.id, key)}
          onClose={() => setConfiguringProvider(null)}
        />
      )}
    </div>
  );
}
