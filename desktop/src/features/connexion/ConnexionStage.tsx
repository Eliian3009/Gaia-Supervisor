import { useCallback, useEffect, useState } from 'react';
import { NetworkHealthDiagnostic, NetworkSnapshot } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ConnexionMetadataRail } from './ConnexionMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
} from '../../components/industrial';

export interface ConnexionStageProps {
  onAuditLogUpdated?: () => void;
}

type ConnexionFilter = 'all' | 'wifi' | 'bluetooth' | 'diagnostic';

export function ConnexionStage({ onAuditLogUpdated }: ConnexionStageProps) {
  const backend = getTauriBackend();
  const [snapshot, setSnapshot] = useState<NetworkSnapshot | null>(null);
  const [diagnostic, setDiagnostic] = useState<NetworkHealthDiagnostic | null>(null);
  const [selectedFilter, setSelectedFilter] = useState<ConnexionFilter>('all');
  const [isRunning, setIsRunning] = useState(false);

  const loadData = useCallback(async () => {
    setIsRunning(true);
    try {
      const [snap, diag] = await Promise.all([
        backend.getNetworkSnapshot(),
        backend.runNetworkDiagnostic(),
      ]);
      setSnapshot(snap);
      setDiagnostic(diag);
      onAuditLogUpdated?.();
    } finally {
      setIsRunning(false);
    }
  }, [backend]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const effectiveSnapshot = diagnostic?.snapshot ?? snapshot;
  const wifiStatus = effectiveSnapshot?.wifi;
  const btStatus = effectiveSnapshot?.bluetooth;
  const diagStatus = diagnostic?.status ?? 'normal';

  const controlRailItems = [
    {
      id: 'all',
      index: '01',
      icon: '📡',
      label: 'BILAN CONNEXIONS',
      status: diagStatus.toUpperCase(),
      active: selectedFilter === 'all',
      onClick: () => setSelectedFilter('all'),
    },
    {
      id: 'wifi',
      index: '02',
      icon: '📶',
      label: 'ADAPTATEUR WI-FI',
      status: wifiStatus?.is_available ? 'DISPONIBLE' : 'INDISPONIBLE',
      active: selectedFilter === 'wifi',
      onClick: () => setSelectedFilter('wifi'),
    },
    {
      id: 'bluetooth',
      index: '03',
      icon: '🔵',
      label: 'ADAPTATEUR BLUETOOTH',
      status: btStatus?.is_available ? 'DISPONIBLE' : 'INDISPONIBLE',
      active: selectedFilter === 'bluetooth',
      onClick: () => setSelectedFilter('bluetooth'),
    },
    {
      id: 'diagnostic',
      index: '04',
      icon: '🩺',
      label: 'DIAGNOSTIC SANTÉ',
      status: `${diagnostic?.issues.length ?? 0} ALERTES`,
      active: selectedFilter === 'diagnostic',
      onClick: () => setSelectedFilter('diagnostic'),
    },
  ];

  const renderUnavailable = (text = 'NON DISPONIBLE') => (
    <span className="text-dim mono font-bold">{text}</span>
  );

  return (
    <div className="connexion-stage knowledge-stage" data-testid="connexion-stage">
      <IndustrialFrame
        testId="connexion-stage-frame"
        title="GAIA-OS · CONNEXION & ADAPTATEURS SANS FIL"
        subtitle="CAPACITÉS WI-FI & BLUETOOTH · DÉCOUVERTE VÉRIDIQUE · LECTURE SEULE · TRUST=0"
        serialBadge="CONN-DISC // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Connexion"
      >
        <ModuleCockpitLayout
          testId="connexion-stage-cockpit"
          leftRail={
            <aside className="knowledge-list-panel" data-testid="connexion-control-rail-panel">
              <ControlRail
                testId="connexion-stage-control-rail"
                title="ADAPTATEURS"
                items={controlRailItems}
                headerAction={
                  <button
                    type="button"
                    className="btn-copper-secondary btn-sm"
                    data-testid="connexion-run-diagnostic-btn"
                    onClick={loadData}
                    disabled={isRunning}
                    title="Exécuter un nouveau diagnostic de connexion"
                  >
                    {isRunning ? 'ÉVALUATION…' : 'DIAGNOSTIC'}
                  </button>
                }
                emptyStateText="Aucun adaptateur disponible"
                ariaLabel="Liste des adaptateurs de connexion"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="knowledge-center-panel" data-testid="connexion-crt-section">
                <CRTPanel
                  testId="connexion-stage-crt-panel"
                  title="TABLEAU DE BORD ADAPTATEURS & CONNEXIONS"
                  status={isRunning ? 'DIAGNOSTIC EN COURS…' : `DIAGNOSTIC : ${diagStatus.toUpperCase()}`}
                  variant={diagStatus === 'critical' ? 'amber' : 'copper'}
                >
                  <div className="industrial-module-editor-wrap">
                    {/* Source and Timestamp Header Banner */}
                    <div className="crt-telemetry-header">
                      <div className="crt-header-cell">
                        <span className="crt-dim">SOURCE:</span>{' '}
                        <strong className="text-amber" data-testid="connexion-source-label">
                          {diagnostic?.source ?? effectiveSnapshot?.source ?? renderUnavailable()}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">ÉVALUÉ LE:</span>{' '}
                        <strong className="mono" data-testid="connexion-evaluated-at-label">
                          {diagnostic?.evaluated_at ?? effectiveSnapshot?.collected_at ?? renderUnavailable()}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">POLITIQUE:</span>{' '}
                        <span className="knowledge-status-pill active" data-testid="connexion-read-only-badge">
                          LECTURE SEULE STRICTE (TRUST=0)
                        </span>
                      </div>
                    </div>

                    {/* Subsystems Content Grid */}
                    <div className="system-subsystems-view">
                      {/* 1. Wi-Fi Adapter Section */}
                      {(selectedFilter === 'all' || selectedFilter === 'wifi') && (
                        <div className="system-telemetry-card" data-testid="connexion-wifi-section">
                          <div className="card-header">
                            <span className="card-title">📶 ADAPTATEUR WI-FI 802.11</span>
                            <span className={`card-badge mono ${wifiStatus?.is_available ? 'text-emerald' : 'text-amber'}`}>
                              {wifiStatus?.state?.toUpperCase() ?? renderUnavailable()}
                            </span>
                          </div>
                          <div className="system-details-grid mono">
                            <div>
                              <span className="dim">DISPONIBILITÉ :</span>{' '}
                              <span>{wifiStatus?.is_available ? 'PRÉSENT & OPÉRATIONNEL' : renderUnavailable('INDISPONIBLE')}</span>
                            </div>
                            <div>
                              <span className="dim">NOM ADAPTATEUR :</span>{' '}
                              <span>{wifiStatus?.adapter_name ?? renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">RÉSEAU SSID :</span>{' '}
                              <span>{wifiStatus?.ssid ?? renderUnavailable('NON CONNECTÉ')}</span>
                            </div>
                            <div>
                              <span className="dim">QUALITÉ SIGNAL :</span>{' '}
                              <span>
                                {wifiStatus?.signal_strength_percent != null
                                  ? `${wifiStatus.signal_strength_percent}%`
                                  : renderUnavailable()}
                              </span>
                            </div>
                            <div>
                              <span className="dim">TYPE SÉCURITÉ :</span>{' '}
                              <span>{wifiStatus?.security_type ?? renderUnavailable('AUCUNE / INCONNUE')}</span>
                            </div>
                            <div>
                              <span className="dim">ÉTAT MATÉRIEL :</span>{' '}
                              <span>
                                {wifiStatus?.is_hardware_enabled != null
                                  ? wifiStatus.is_hardware_enabled ? 'ACTIVÉ' : 'DÉSACTIVÉ'
                                  : renderUnavailable()}
                              </span>
                            </div>
                            {wifiStatus?.unavailable_reason && (
                              <div className="full-width-cell">
                                <span className="dim">MOTIF D'INDISPONIBILITÉ :</span>{' '}
                                <span className="text-amber" data-testid="connexion-wifi-reason">
                                  {wifiStatus.unavailable_reason}
                                </span>
                              </div>
                            )}
                          </div>
                        </div>
                      )}

                      {/* 2. Bluetooth Adapter Section */}
                      {(selectedFilter === 'all' || selectedFilter === 'bluetooth') && (
                        <div className="system-telemetry-card" data-testid="connexion-bluetooth-section">
                          <div className="card-header">
                            <span className="card-title">🔵 CONTRÔLEUR BLUETOOTH BLE</span>
                            <span className={`card-badge mono ${btStatus?.is_available ? 'text-emerald' : 'text-amber'}`}>
                              {btStatus?.state?.toUpperCase() ?? renderUnavailable()}
                            </span>
                          </div>
                          <div className="system-details-grid mono">
                            <div>
                              <span className="dim">DISPONIBILITÉ :</span>{' '}
                              <span>{btStatus?.is_available ? 'PRÉSENT & ALIMENTÉ' : renderUnavailable('INDISPONIBLE')}</span>
                            </div>
                            <div>
                              <span className="dim">NOM ADAPTATEUR :</span>{' '}
                              <span>{btStatus?.adapter_name ?? renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">ALIMENTATION RADIO :</span>{' '}
                              <span>
                                {btStatus?.is_powered != null
                                  ? btStatus.is_powered ? 'ACTIVE (ON)' : 'COUPÉE (OFF)'
                                  : renderUnavailable()}
                              </span>
                            </div>
                            <div>
                              <span className="dim">PÉRIPHÉRIQUES APPAIRÉS :</span>{' '}
                              <span>
                                {btStatus?.paired_devices_count != null
                                  ? `${btStatus.paired_devices_count} connus`
                                  : renderUnavailable()}
                              </span>
                            </div>
                            {btStatus?.unavailable_reason && (
                              <div className="full-width-cell">
                                <span className="dim">MOTIF D'INDISPONIBILITÉ :</span>{' '}
                                <span className="text-amber" data-testid="connexion-bluetooth-reason">
                                  {btStatus.unavailable_reason}
                                </span>
                              </div>
                            )}
                          </div>
                        </div>
                      )}

                      {/* 3. Diagnostic & Remediation Section */}
                      {(selectedFilter === 'all' || selectedFilter === 'diagnostic') && (
                        <div className="system-telemetry-card" data-testid="connexion-diagnostic-section">
                          <div className="card-header">
                            <span className="card-title">🩺 DIAGNOSTIC SANTÉ RÉSEAU & REMÉDIATION</span>
                            <span
                              className={`card-badge mono ${diagStatus === 'normal' ? 'text-emerald' : 'text-amber'}`}
                              data-testid="connexion-diagnostic-status"
                            >
                              {diagStatus.toUpperCase()}
                            </span>
                          </div>

                          {(!diagnostic?.issues || diagnostic.issues.length === 0) ? (
                            <div className="knowledge-empty-state inline">
                              <span className="text-emerald mono font-bold">
                                ✓ Aucun problème détecté. Les interfaces de communication sont conformes.
                              </span>
                            </div>
                          ) : (
                            <ul className="sante-issues-list mono" data-testid="connexion-issues-list">
                              {diagnostic.issues.map((issue, idx) => (
                                <li key={`issue-${idx}`} className={`sante-issue-item severity-${issue.severity}`}>
                                  <div className="issue-main">
                                    <span className="issue-subsystem text-copper font-bold">[{issue.subsystem.toUpperCase()}]</span>{' '}
                                    <span className="issue-msg">{issue.message}</span>
                                  </div>
                                </li>
                              ))}
                            </ul>
                          )}

                          {diagnostic?.remediation_guidance && diagnostic.remediation_guidance.length > 0 && (
                            <div className="connexion-remediation-wrap mt-3">
                              <span className="dim mono font-bold text-copper">CONSEILS DE REMÉDIATION SÉCURISÉE :</span>
                              <ul className="sante-guidance-list mono mt-2">
                                {diagnostic.remediation_guidance.map((g, idx) => (
                                  <li key={`guidance-${idx}`} className="guidance-item">
                                    <span className="guidance-badge mono">[LECTURE SEULE]</span>{' '}
                                    <span className="guidance-text">{g.suggestion}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="connexion-stage-instrument-strip"
                ariaLabel="Bandeau de statut des adaptateurs sans fil"
                items={[
                  {
                    id: 'connexion-telemetry-wifi',
                    label: 'WI-FI 802.11',
                    badge: wifiStatus?.state?.toUpperCase() ?? 'N/A',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>ÉTAT : {wifiStatus?.is_available ? 'DISPONIBLE' : 'INDISPONIBLE'}</span>
                        <span>SSID : {wifiStatus?.ssid ?? 'AUCUN'}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'connexion-telemetry-bt',
                    label: 'BLUETOOTH',
                    badge: btStatus?.state?.toUpperCase() ?? 'N/A',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>RADIO : {btStatus?.is_powered ? 'ON' : 'OFF / N/A'}</span>
                        <span>APPAREILS : {btStatus?.paired_devices_count ?? 0}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'connexion-telemetry-trust0',
                    label: 'SÉCURITÉ TRUST=0',
                    badge: 'LECTURE SEULE',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>AUCUN ACCÈS IDENTIFIANTS</span>
                        <span>ZÉRO COMMANDE DE MUTATION</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone">
              <ConnexionMetadataRail
                testId="connexion-status-rail"
                title="CONNEXION TELEMETRY"
                statusLabel={diagStatus.toUpperCase()}
                statusVariant={diagStatus === 'normal' ? 'active' : 'degraded'}
                fields={[
                  { label: 'SOURCE', value: diagnostic?.source ?? 'N/A' },
                  { label: 'TIMESTAMP', value: diagnostic?.evaluated_at ?? 'N/A' },
                  { label: 'WIFI STATE', value: wifiStatus?.state ?? 'N/A' },
                  { label: 'BT STATE', value: btStatus?.state ?? 'N/A' },
                  { label: 'DIAG STATUS', value: diagStatus },
                  { label: 'ISSUES', value: String(diagnostic?.issues.length ?? 0) },
                ]}
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="connexion-stage-gauge"
                  label="QUALITÉ WI-FI"
                  value={wifiStatus?.signal_strength_percent ?? 0}
                  min={0}
                  max={100}
                  unit="%"
                  captionText={
                    wifiStatus?.signal_strength_percent != null
                      ? `${wifiStatus.signal_strength_percent}%`
                      : 'INDISPONIBLE'
                  }
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
