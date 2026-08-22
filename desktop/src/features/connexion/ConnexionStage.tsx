import { useCallback, useEffect, useState } from 'react';
import {
  NetworkConnectionAction,
  NetworkConnectionCapabilities,
  NetworkConnectionDraft,
  NetworkConnectionPreview,
  NetworkConnectionResult,
  NetworkConnectionTarget,
  NetworkHealthDiagnostic,
  NetworkSnapshot,
} from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ConnexionMetadataRail } from './ConnexionMetadataRail';
import { DecryptAutoriseSection } from './DecryptAutoriseSection';
import { TerminalSecuriseSection } from '../create/TerminalSecuriseSection';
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

type ConnexionFilter = 'all' | 'wifi' | 'bluetooth' | 'diagnostic' | 'trust0';

interface SupportedActionSpec {
  id: string;
  action: NetworkConnectionAction;
  label: string;
  buildTarget: (snapshot: NetworkSnapshot) => NetworkConnectionTarget | null;
}

function buildSupportedActions(
  caps: NetworkConnectionCapabilities,
  snapshot: NetworkSnapshot | null
): SupportedActionSpec[] {
  if (!snapshot || caps.support_level === 'not_supported') return [];

  const specs: SupportedActionSpec[] = [];

  if (caps.wifi_disconnect && snapshot.wifi.adapter_name) {
    specs.push({
      id: 'wifi-disconnect',
      action: 'wifi_disconnect',
      label: 'DÉCONNECTER WI-FI',
      buildTarget: (snap) => ({
        target_id: snap.wifi.adapter_name ?? 'wlan0',
        target_kind: 'wifi',
        display_name: snap.wifi.ssid ?? snap.wifi.adapter_name ?? 'Wi-Fi',
        interface_name: snap.wifi.adapter_name,
        mac_address: null,
      }),
    });
  }

  if (caps.wifi_connect && snapshot.wifi.adapter_name) {
    specs.push({
      id: 'wifi-connect',
      action: 'wifi_connect',
      label: 'CONNECTER WI-FI',
      buildTarget: (snap) => ({
        target_id: snap.wifi.adapter_name ?? 'wlan0',
        target_kind: 'wifi',
        display_name: snap.wifi.ssid ?? snap.wifi.adapter_name ?? 'Wi-Fi',
        interface_name: snap.wifi.adapter_name,
        mac_address: null,
      }),
    });
  }

  if (caps.ethernet_disconnect) {
    const eth = snapshot.interfaces.find((i) => i.interface_type === 'ethernet' && i.is_up);
    if (eth) {
      specs.push({
        id: 'eth-disconnect',
        action: 'ethernet_disconnect',
        label: 'DÉCONNECTER ETHERNET',
        buildTarget: () => ({
          target_id: eth.name,
          target_kind: 'ethernet',
          display_name: eth.display_name ?? eth.name,
          interface_name: eth.name,
          mac_address: eth.mac_address,
        }),
      });
    }
  }

  if (caps.bluetooth_pair && snapshot.bluetooth.adapter_name) {
    specs.push({
      id: 'bt-pair',
      action: 'bluetooth_pair',
      label: 'APPAIRER BLUETOOTH',
      buildTarget: () => ({
        target_id: 'bt-pending-device',
        target_kind: 'bluetooth',
        display_name: 'Périphérique Bluetooth cible',
        interface_name: snapshot.bluetooth.adapter_name,
        mac_address: null,
      }),
    });
  }

  return specs;
}

export function ConnexionStage({ onAuditLogUpdated }: ConnexionStageProps) {
  const backend = getTauriBackend();
  const [snapshot, setSnapshot] = useState<NetworkSnapshot | null>(null);
  const [diagnostic, setDiagnostic] = useState<NetworkHealthDiagnostic | null>(null);
  const [capabilities, setCapabilities] = useState<NetworkConnectionCapabilities | null>(null);
  const [selectedFilter, setSelectedFilter] = useState<ConnexionFilter>('all');
  const [isRunning, setIsRunning] = useState(false);
  const [preview, setPreview] = useState<NetworkConnectionPreview | null>(null);
  const [draft, setDraft] = useState<NetworkConnectionDraft | null>(null);
  const [lastResult, setLastResult] = useState<NetworkConnectionResult | null>(null);
  const [trustError, setTrustError] = useState<string | null>(null);
  const [isTrustBusy, setIsTrustBusy] = useState(false);

  const loadData = useCallback(async () => {
    setIsRunning(true);
    try {
      const [snap, diag, caps] = await Promise.all([
        backend.getNetworkSnapshot(),
        backend.runNetworkDiagnostic(),
        backend.getNetworkConnectionCapabilities(),
      ]);
      setSnapshot(snap);
      setDiagnostic(diag);
      setCapabilities(caps);
    } finally {
      setIsRunning(false);
    }
  }, [backend]);

  useEffect(() => {
    loadData().then(() => onAuditLogUpdated?.());
  }, [loadData]);

  const effectiveSnapshot = diagnostic?.snapshot ?? snapshot;
  const wifiStatus = effectiveSnapshot?.wifi;
  const btStatus = effectiveSnapshot?.bluetooth;
  const diagStatus = diagnostic?.status ?? 'normal';
  const supportedActions = buildSupportedActions(capabilities ?? {
    platform: 'unknown',
    support_level: 'not_supported',
    wifi_connect: false,
    wifi_disconnect: false,
    ethernet_connect: false,
    ethernet_disconnect: false,
    bluetooth_pair: false,
    bluetooth_unpair: false,
    bluetooth_connect: false,
    bluetooth_disconnect: false,
    unavailable_reason: null,
  }, effectiveSnapshot);

  const handlePreview = async (spec: SupportedActionSpec) => {
    if (!effectiveSnapshot) return;
    const target = spec.buildTarget(effectiveSnapshot);
    if (!target) return;

    setIsTrustBusy(true);
    setTrustError(null);
    setPreview(null);
    setDraft(null);
    setLastResult(null);
    try {
      const p = await backend.previewNetworkConnection(spec.action, target);
      setPreview(p);
      if (p.is_confirmable) {
        const d = await backend.requestNetworkConnectionDraft({
          action: p.action,
          target: p.target,
          action_digest: p.action_digest,
        });
        setDraft(d);
      }
      onAuditLogUpdated?.();
    } catch (e) {
      setTrustError(e instanceof Error ? e.message : String(e));
    } finally {
      setIsTrustBusy(false);
    }
  };

  const handleConfirm = async (confirmed: boolean) => {
    if (!draft || !preview) return;
    setIsTrustBusy(true);
    setTrustError(null);
    try {
      const result = await backend.confirmNetworkConnection({
        token: draft.token,
        action: preview.action,
        target: preview.target,
        action_digest: preview.action_digest,
        confirmed,
      });
      setLastResult(result);
      setPreview(null);
      setDraft(null);
      onAuditLogUpdated?.();
      if (result.success) {
        await loadData();
      }
    } catch (e) {
      setTrustError(e instanceof Error ? e.message : String(e));
    } finally {
      setIsTrustBusy(false);
    }
  };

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
    {
      id: 'trust0',
      index: '05',
      icon: '🔐',
      label: 'TRUST=0 MUTATIONS',
      status: supportedActions.length > 0 ? `${supportedActions.length} ACTIONS` : 'INDISPONIBLE',
      active: selectedFilter === 'trust0',
      onClick: () => setSelectedFilter('trust0'),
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
        subtitle="CAPACITÉS WI-FI & BLUETOOTH · DÉCOUVERTE VÉRIDIQUE · TRUST=0 SÉCURISÉ"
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
                        <span
                          className="knowledge-status-pill active"
                          data-testid="connexion-read-only-badge"
                        >
                          {supportedActions.length > 0
                            ? 'TRUST=0 · PREVIEW/CONFIRM UNIQUEMENT'
                            : 'LECTURE SEULE · MUTATIONS NON SUPPORTÉES'}
                        </span>
                      </div>
                    </div>

                    <div className="system-subsystems-view">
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

                      {(selectedFilter === 'all' || selectedFilter === 'trust0') && (
                        <div className="system-telemetry-card" data-testid="connexion-trust0-section">
                          <div className="card-header">
                            <span className="card-title">🔐 OPÉRATIONS TRUST=0 (PREVIEW / CONFIRM)</span>
                            <span className="card-badge mono text-copper" data-testid="connexion-trust0-capability-badge">
                              {capabilities?.platform?.toUpperCase() ?? 'N/A'} · {capabilities?.support_level?.toUpperCase() ?? 'N/A'}
                            </span>
                          </div>

                          {capabilities?.unavailable_reason && (
                            <p className="mono text-amber" data-testid="connexion-trust0-unavailable-reason">
                              {capabilities.unavailable_reason}
                            </p>
                          )}

                          {supportedActions.length === 0 ? (
                            <p className="mono text-dim" data-testid="connexion-trust0-no-actions">
                              Aucune opération de connexion confirmable sur cette plateforme.
                            </p>
                          ) : (
                            <div className="connexion-trust0-actions mono" data-testid="connexion-trust0-actions">
                              {supportedActions.map((spec) => (
                                <button
                                  key={spec.id}
                                  type="button"
                                  className="btn-copper-secondary btn-sm"
                                  data-testid={`connexion-preview-${spec.id}`}
                                  disabled={isTrustBusy}
                                  onClick={() => handlePreview(spec)}
                                >
                                  PRÉVISUALISER · {spec.label}
                                </button>
                              ))}
                            </div>
                          )}

                          {preview && (
                            <div className="connexion-trust0-preview mt-3 mono" data-testid="connexion-trust0-preview">
                              <div><span className="dim">DESCRIPTION :</span> {preview.description}</div>
                              <div><span className="dim">CIBLE :</span> {preview.target.display_name} ({preview.target.target_id})</div>
                              <div><span className="dim">RISQUE :</span> {preview.risk_summary}</div>
                              {preview.credential_ref && (
                                <div data-testid="connexion-credential-ref">
                                  <span className="dim">RÉF. IDENTIFIANT :</span>{' '}
                                  {preview.credential_ref.store_id} / {preview.credential_ref.key_id}
                                </div>
                              )}
                              {preview.is_confirmable && draft && (
                                <div className="connexion-trust0-confirm-row mt-2">
                                  <button
                                    type="button"
                                    className="btn-copper-primary btn-sm"
                                    data-testid="btn-confirm-network-action"
                                    disabled={isTrustBusy}
                                    onClick={() => handleConfirm(true)}
                                  >
                                    CONFIRMER TRUST=0
                                  </button>
                                  <button
                                    type="button"
                                    className="btn-copper-secondary btn-sm"
                                    data-testid="btn-deny-network-action"
                                    disabled={isTrustBusy}
                                    onClick={() => handleConfirm(false)}
                                  >
                                    REFUSER
                                  </button>
                                </div>
                              )}
                            </div>
                          )}

                          {lastResult && (
                            <p
                              className={`mono mt-2 ${lastResult.success ? 'text-emerald' : 'text-amber'}`}
                              data-testid="connexion-trust0-result"
                            >
                              {lastResult.message} · audit={lastResult.audit_outcome}
                            </p>
                          )}

                          {trustError && (
                            <p className="mono text-amber mt-2" data-testid="connexion-trust0-error">
                              {trustError}
                            </p>
                          )}

                          <DecryptAutoriseSection onAuditLogUpdated={onAuditLogUpdated} />

                          <TerminalSecuriseSection />
                        </div>
                      )}
                    </div>
                  </div>
                </CRTPanel>
              </section>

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
                    badge: supportedActions.length > 0 ? 'PREVIEW/CONFIRM' : 'LECTURE SEULE',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>AUCUN SECRET EN CLAIR</span>
                        <span>RÉF. CREDENTIAL STORE UNIQUEMENT</span>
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
                trust0Enabled={supportedActions.length > 0}
                fields={[
                  { label: 'SOURCE', value: diagnostic?.source ?? 'N/A' },
                  { label: 'TIMESTAMP', value: diagnostic?.evaluated_at ?? 'N/A' },
                  { label: 'WIFI STATE', value: wifiStatus?.state ?? 'N/A' },
                  { label: 'BT STATE', value: btStatus?.state ?? 'N/A' },
                  { label: 'PLATFORM', value: capabilities?.platform ?? 'N/A' },
                  { label: 'SUPPORT', value: capabilities?.support_level ?? 'N/A' },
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
