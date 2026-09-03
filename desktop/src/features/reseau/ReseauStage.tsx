import { useCallback, useEffect, useState } from 'react';
import { DeepDiagnosticReport, NetworkSnapshot } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ReseauMetadataRail } from './ReseauMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
  OperationNotice,
} from '../../components/industrial';

export interface ReseauStageProps {
  onAuditLogUpdated?: () => void;
}

type ReseauView = 'all' | 'interfaces' | 'connectivity' | 'traffic' | 'deep';

function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KiB', 'MiB', 'GiB', 'TiB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${(bytes / Math.pow(k, i)).toFixed(1)} ${sizes[i]}`;
}

export function ReseauStage({ onAuditLogUpdated }: ReseauStageProps) {
  const backend = getTauriBackend();
  const [snapshot, setSnapshot] = useState<NetworkSnapshot | null>(null);
  const [deepReport, setDeepReport] = useState<DeepDiagnosticReport | null>(null);
  const [selectedView, setSelectedView] = useState<ReseauView>('all');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadSnapshot = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const snap = await backend.getNetworkSnapshot();
      setSnapshot(snap);
      onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsLoading(false);
    }
  }, [backend]);

  const loadDeepDiagnostic = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const report = await backend.runDeepDiagnostic();
      setDeepReport(report);
      onAuditLogUpdated?.();
    } catch (err) {
      // Truthful failure: keep previous report, surface NON DISPONIBLE in view.
      console.warn('Diagnostic profond indisponible:', err);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsLoading(false);
    }
  }, [backend]);

  useEffect(() => {
    loadSnapshot();
  }, [loadSnapshot]);

  const activeIfaces = snapshot?.interfaces.filter((i) => i.is_up) ?? [];
  const totalReceivedBytes = snapshot?.interfaces.reduce((acc, i) => acc + i.received_bytes, 0) ?? 0;
  const totalTransmittedBytes = snapshot?.interfaces.reduce((acc, i) => acc + i.transmitted_bytes, 0) ?? 0;

  const controlRailItems = [
    {
      id: 'all',
      index: '01',
      icon: '📊',
      label: 'VUE GLOBALE',
      status: 'TOUT',
      active: selectedView === 'all',
      onClick: () => setSelectedView('all'),
    },
    {
      id: 'interfaces',
      index: '02',
      icon: '🔌',
      label: 'INTERFACES LOCALES',
      status: `${snapshot?.interfaces.length ?? 0} IFACE`,
      active: selectedView === 'interfaces',
      onClick: () => setSelectedView('interfaces'),
    },
    {
      id: 'connectivity',
      index: '03',
      icon: '🌐',
      label: 'ROUTAGE & PASSERELLES',
      status: snapshot?.connectivity.status?.toUpperCase() ?? 'INCONNU',
      active: selectedView === 'connectivity',
      onClick: () => setSelectedView('connectivity'),
    },
    {
      id: 'traffic',
      index: '04',
      icon: '📈',
      label: 'TRAFIC & COMPTEURS',
      status: `${activeIfaces.length} ACTIVES`,
      active: selectedView === 'traffic',
      onClick: () => setSelectedView('traffic'),
    },
    {
      id: 'deep',
      index: '05',
      icon: '🔬',
      label: 'DIAGNOSTIC PROFOND',
      status: deepReport ? 'RELEVÉ OK' : 'NON LANCÉ',
      active: selectedView === 'deep',
      onClick: () => {
        setSelectedView('deep');
        if (!deepReport) loadDeepDiagnostic();
      },
    },
  ];

  const renderUnavailable = (text = 'NON DISPONIBLE') => (
    <span className="text-dim mono font-bold">{text}</span>
  );

  return (
    <div className="reseau-stage knowledge-stage" data-testid="reseau-stage">
      <IndustrialFrame
        testId="reseau-stage-frame"
        title="GAIA-OS · RÉSEAU & INTERFACES LOCALES"
        subtitle="SURVEILLANCE DU ROUTAGE & COMPTEURS LOCAUX · LECTURE SEULE · TRUST=0"
        serialBadge="NET-DISC // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Réseau"
      >
        <ModuleCockpitLayout
          testId="reseau-stage-cockpit"
          leftRail={
            <aside className="knowledge-list-panel" data-testid="reseau-control-rail-panel">
              <ControlRail
                testId="reseau-stage-control-rail"
                title="SECTIONS RÉSEAU"
                items={controlRailItems}
                headerAction={
                  <button
                    type="button"
                    className="btn-copper-secondary btn-sm"
                    data-testid="reseau-refresh-btn"
                    onClick={loadSnapshot}
                    disabled={isLoading}
                    title="Actualiser la découverte réseau locale"
                  >
                    {isLoading ? 'ACTUALISATION…' : 'ACTUALISER'}
                  </button>
                }
                emptyStateText="Aucune section disponible"
                ariaLabel="Liste des sections réseau"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="knowledge-center-panel" data-testid="reseau-crt-section">
                <CRTPanel
                  testId="reseau-stage-crt-panel"
                  title="TABLEAU DE DÉCOUVERTE RÉSEAU"
                  status={isLoading ? 'LECTURE DES INTERFACES…' : 'DONNÉES LOCALES À JOUR'}
                >
                  {error && (
                    <OperationNotice
                      testId="reseau-error"
                      message={`Lecture réseau impossible : ${error}`}
                      onRetry={selectedView === 'deep' ? loadDeepDiagnostic : loadSnapshot}
                    />
                  )}
                  <div className="industrial-module-editor-wrap">
                    {/* Source and Collection Timestamp Header Banner */}
                    <div className="crt-telemetry-header">
                      <div className="crt-header-cell">
                        <span className="crt-dim">SOURCE:</span>{' '}
                        <strong className="text-amber" data-testid="reseau-source-label">
                          {snapshot?.source ?? renderUnavailable()}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">HORODATAGE:</span>{' '}
                        <strong className="mono" data-testid="reseau-collected-at-label">
                          {snapshot?.collected_at ?? renderUnavailable()}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">STATUT:</span>{' '}
                        <strong className="text-copper">
                          {snapshot?.connectivity.status?.toUpperCase() ?? renderUnavailable()}
                        </strong>
                      </div>
                    </div>

                    {/* Subsystems Content Grid */}
                    <div className="system-subsystems-view">
                      {/* 1. Interfaces Section */}
                      {(selectedView === 'all' || selectedView === 'interfaces') && (
                        <div className="system-telemetry-card" data-testid="reseau-interfaces-section">
                          <div className="card-header">
                            <span className="card-title">🔌 INTERFACES RÉSEAU LOCALES</span>
                            <span className="card-badge mono">
                              {snapshot?.interfaces ? `${snapshot.interfaces.length} INTERFACES` : renderUnavailable()}
                            </span>
                          </div>

                          {(!snapshot?.interfaces || snapshot.interfaces.length === 0) ? (
                            <div className="knowledge-empty-state inline" data-testid="reseau-interfaces-empty">
                              {renderUnavailable('AUCUNE INTERFACE DÉTECTÉE')}
                            </div>
                          ) : (
                            <div className="system-disks-table-wrap">
                              <table className="copper-table mono">
                                <thead>
                                  <tr>
                                    <th>NOM / TYPE</th>
                                    <th>ÉTAT</th>
                                    <th>ADRESSES IP</th>
                                    <th>MAC</th>
                                    <th>REÇU / TRANS</th>
                                  </tr>
                                </thead>
                                <tbody>
                                  {snapshot.interfaces.map((iface) => (
                                    <tr key={iface.name}>
                                      <td className="text-copper font-bold">
                                        {iface.name} {iface.display_name ? `(${iface.display_name})` : ''}
                                        {iface.is_loopback && <span className="text-dim"> [LOOPBACK]</span>}
                                      </td>
                                      <td>
                                        <span className={`status-pill ${iface.is_up ? 'active' : 'idle'}`}>
                                          {iface.is_up ? 'ACTIF' : 'INACTIF'}
                                        </span>
                                      </td>
                                      <td>
                                        {iface.ips.length > 0 ? iface.ips.join(', ') : renderUnavailable('AUCUNE IP')}
                                      </td>
                                      <td>{iface.mac_address ?? renderUnavailable('N/A')}</td>
                                      <td>
                                        {formatBytes(iface.received_bytes)} / {formatBytes(iface.transmitted_bytes)}
                                      </td>
                                    </tr>
                                  ))}
                                </tbody>
                              </table>
                            </div>
                          )}
                        </div>
                      )}

                      {/* 2. Connectivity & Routing Section */}
                      {(selectedView === 'all' || selectedView === 'connectivity') && (
                        <div className="system-telemetry-card" data-testid="reseau-connectivity-section">
                          <div className="card-header">
                            <span className="card-title">🌐 CONNECTIVITÉ & ROUTAGE LOCAL</span>
                            <span className="card-badge mono">
                              {snapshot?.connectivity.status?.toUpperCase() ?? renderUnavailable()}
                            </span>
                          </div>
                          <div className="system-details-grid mono">
                            <div>
                              <span className="dim">PASSERELLE PAR DÉFAUT :</span>{' '}
                              <span data-testid="reseau-gateway-value">
                                {snapshot?.connectivity.default_gateway ?? renderUnavailable('NON DISPONIBLE')}
                              </span>
                            </div>
                            <div>
                              <span className="dim">SERVEURS DNS :</span>{' '}
                              <span data-testid="reseau-dns-value">
                                {snapshot?.connectivity.dns_servers && snapshot.connectivity.dns_servers.length > 0
                                  ? snapshot.connectivity.dns_servers.join(', ')
                                  : renderUnavailable('AUCUN SERVEUR')}
                              </span>
                            </div>
                            <div>
                              <span className="dim">NOM D'HÔTE LOCAL :</span>{' '}
                              <span>{snapshot?.connectivity.hostname ?? renderUnavailable('NON DÉFINI')}</span>
                            </div>
                            <div>
                              <span className="dim">PROTOCOLES IP :</span>{' '}
                              <span>
                                IPv4: {snapshot?.connectivity.ipv4_available ? 'OUI' : 'NON'} | IPv6:{' '}
                                {snapshot?.connectivity.ipv6_available ? 'OUI' : 'NON'}
                              </span>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* 3. Traffic Counters Section */}
                      {(selectedView === 'all' || selectedView === 'traffic') && (
                        <div className="system-telemetry-card" data-testid="reseau-traffic-section">
                          <div className="card-header">
                            <span className="card-title">📈 VOLUMÉTRIE DU TRAFIC RÉSEAU</span>
                            <span className="card-badge mono">{activeIfaces.length} ACTIVES</span>
                          </div>
                          <div className="system-details-grid mono">
                            <div>
                              <span className="dim">TOTAL OCTETS REÇUS :</span>{' '}
                              <span className="text-copper">{formatBytes(totalReceivedBytes)}</span>
                            </div>
                            <div>
                              <span className="dim">TOTAL OCTETS TRANSMIS :</span>{' '}
                              <span className="text-amber">{formatBytes(totalTransmittedBytes)}</span>
                            </div>
                            <div>
                              <span className="dim">INTERFACES ACTIVES :</span>{' '}
                              <span>{activeIfaces.length} / {snapshot?.interfaces.length ?? 0}</span>
                            </div>
                            <div>
                              <span className="dim">MODE TRANSMISSION :</span>{' '}
                              <span className="text-dim">LECTURE STATISTIQUES NOYAU</span>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* 4. Deep Diagnostic Section (read-only) */}
                      {selectedView === 'deep' && (
                        <div className="system-telemetry-card" data-testid="reseau-deep-section">
                          <div className="card-header">
                            <span className="card-title">🔬 DIAGNOSTIC PROFOND LOCAL (LECTURE SEULE)</span>
                            <button
                              type="button"
                              className="btn-refresh"
                              data-testid="deep-diagnostic-refresh"
                              onClick={loadDeepDiagnostic}
                            >
                              ⟳ RELEVÉ PROFOND
                            </button>
                          </div>
                          {!deepReport ? (
                            <p className="mono text-dim" data-testid="deep-unavailable">
                              AUCUN RELEVÉ — CLIQUER SUR « RELEVÉ PROFOND »
                            </p>
                          ) : (
                            <div className="system-details-grid mono">
                              <div>
                                <span className="dim">SOURCE :</span>{' '}
                                <span>{deepReport.source}</span>
                              </div>
                              <div>
                                <span className="dim">ROUTES (IPV4) :</span>{' '}
                                <span>{deepReport.routes.length} entrées</span>
                              </div>
                              <div>
                                <span className="dim">PASSERELLE PAR DÉFAUT :</span>{' '}
                                <span data-testid="deep-default-gateway">
                                  {deepReport.routes.find(r => r.destination === 'default')?.gateway
                                    ?? deepReport.routes.find(r => r.destination === '0.0.0.0')?.gateway
                                    ?? renderUnavailable('NON DISPONIBLE')}
                                </span>
                              </div>
                              <div>
                                <span className="dim">SERVEURS DNS :</span>{' '}
                                <span data-testid="deep-dns-servers">
                                  {deepReport.dns.servers.length ? deepReport.dns.servers.join(', ') : renderUnavailable()}
                                </span>
                              </div>
                              <div>
                                <span className="dim">VOLUMES :</span>{' '}
                                <span>{deepReport.disks.length} montés</span>
                              </div>
                              <div>
                                <span className="dim">PRIVILÈGES ÉLEVÉS :</span>{' '}
                                <span>{deepReport.permissions.elevated ? 'OUI' : 'NON'}</span>
                              </div>
                              <div>
                                <span className="dim">PARE-FEU (ÉTAT) :</span>{' '}
                                <span data-testid="deep-firewall-state">
                                  {deepReport.permissions.firewall_state ?? renderUnavailable()}
                                </span>
                              </div>
                              <div>
                                <span className="dim">OUTILS OS PRÉSENTS :</span>{' '}
                                <span>{deepReport.permissions.tools_present.join(', ') || renderUnavailable()}</span>
                              </div>
                              {deepReport.services_summary.running_named.length > 0 && (
                                <div className="full-width-cell">
                                  <span className="dim">SERVICES ACTIFS (20 MAX) :</span>{' '}
                                  <span>{deepReport.services_summary.running_named.join(', ')}</span>
                                </div>
                              )}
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
                testId="reseau-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie réseau"
                items={[
                  {
                    id: 'reseau-telemetry-ifaces',
                    label: 'INTERFACES',
                    badge: `${snapshot?.interfaces.length ?? 0}`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>TOTAL : {snapshot?.interfaces.length ?? 0}</span>
                        <span>ACTIVES : {activeIfaces.length}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'reseau-telemetry-traffic',
                    label: 'TRAFIC TOTAL',
                    badge: formatBytes(totalReceivedBytes + totalTransmittedBytes),
                    content: (
                      <div className="telemetry-readout mono">
                        <span>RX : {formatBytes(totalReceivedBytes)}</span>
                        <span>TX : {formatBytes(totalTransmittedBytes)}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'reseau-telemetry-trust0',
                    label: 'CONTRÔLE RÉSEAU',
                    badge: 'TRUST=0',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>LECTURE SEULE STRICTE</span>
                        <span>ZÉRO GESTION MUTANTE</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone">
              <ReseauMetadataRail
                testId="reseau-status-rail"
                title="RÉSEAU TELEMETRY"
                statusLabel={snapshot?.connectivity.status?.toUpperCase() ?? 'IDLE'}
                statusVariant={
                  snapshot?.connectivity.status === 'online'
                    ? 'active'
                    : snapshot?.connectivity.status === 'local_only'
                    ? 'degraded'
                    : 'idle'
                }
                fields={[
                  { label: 'SOURCE', value: snapshot?.source ?? 'N/A' },
                  { label: 'TIMESTAMP', value: snapshot?.collected_at ?? 'N/A' },
                  { label: 'ÉTAT', value: snapshot?.connectivity.status ?? 'N/D' },
                  { label: 'GATEWAY', value: snapshot?.connectivity.default_gateway ?? 'N/A' },
                  { label: 'DNS', value: snapshot?.connectivity.dns_servers?.join(', ') || 'N/A' },
                  { label: 'INTERFACES', value: String(snapshot?.interfaces.length ?? 0) },
                ]}
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="reseau-stage-gauge"
                  label="ACTIVES %"
                  value={
                    snapshot?.interfaces.length
                      ? Math.round((activeIfaces.length / snapshot.interfaces.length) * 100)
                      : 0
                  }
                  min={0}
                  max={100}
                  unit="%"
                  captionText={`${activeIfaces.length} / ${snapshot?.interfaces.length ?? 0}`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
