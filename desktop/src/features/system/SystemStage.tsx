import { useCallback, useEffect, useState } from 'react';
import { SystemSnapshot } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { SystemMetadataRail } from './SystemMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
  OperationNotice,
} from '../../components/industrial';

export interface SystemStageProps {
  onAuditLogUpdated?: () => void;
}

type SubsystemView = 'all' | 'cpu' | 'memory' | 'disks' | 'os' | 'processes';

export function SystemStage({ onAuditLogUpdated }: SystemStageProps) {
  const backend = getTauriBackend();
  const [snapshot, setSnapshot] = useState<SystemSnapshot | null>(null);
  const [selectedView, setSelectedView] = useState<SubsystemView>('all');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadSnapshot = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const snap = await backend.getSystemSnapshot();
      setSnapshot(snap);
      onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsLoading(false);
    }
  }, [backend]);

  useEffect(() => {
    loadSnapshot();
  }, [loadSnapshot]);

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
      id: 'cpu',
      index: '02',
      icon: '⚡',
      label: 'PROCESSEUR (CPU)',
      status: snapshot?.cpu.usage_percent != null ? `${snapshot.cpu.usage_percent.toFixed(1)}%` : 'INDISPONIBLE',
      active: selectedView === 'cpu',
      onClick: () => setSelectedView('cpu'),
    },
    {
      id: 'memory',
      index: '03',
      icon: '🧠',
      label: 'MÉMOIRE & SWAP',
      status: snapshot?.memory.usage_percent != null ? `${snapshot.memory.usage_percent.toFixed(1)}%` : 'INDISPONIBLE',
      active: selectedView === 'memory',
      onClick: () => setSelectedView('memory'),
    },
    {
      id: 'disks',
      index: '04',
      icon: '💾',
      label: 'VOLUMES & DISQUES',
      status: `${snapshot?.disks.length ?? 0} VOL`,
      active: selectedView === 'disks',
      onClick: () => setSelectedView('disks'),
    },
    {
      id: 'os',
      index: '05',
      icon: '🐧',
      label: 'SYSTÈME D\'EXPLOITATION',
      status: snapshot?.os.name ? 'DÉTECTÉ' : 'INDISPONIBLE',
      active: selectedView === 'os',
      onClick: () => setSelectedView('os'),
    },
    {
      id: 'processes',
      index: '06',
      icon: '⚙️',
      label: 'PROCESSUS LOCAUX',
      status: snapshot?.process_summary.total_processes != null ? `${snapshot.process_summary.total_processes} PROC` : 'INDISPONIBLE',
      active: selectedView === 'processes',
      onClick: () => setSelectedView('processes'),
    },
  ];

  const cpuPercent = snapshot?.cpu.usage_percent ?? 0;
  const memPercent = snapshot?.memory.usage_percent ?? 0;

  const renderUnavailable = () => (
    <span className="text-dim mono font-bold">NON DISPONIBLE</span>
  );

  return (
    <div className="system-stage knowledge-stage" data-testid="system-stage">
      <IndustrialFrame
        testId="system-stage-frame"
        title="GAIA-OS · TÉLÉMÉTRIE & ÉTAT DU SYSTÈME"
        subtitle="SURVEILLANCE MATÉRIELLE & LOGICIELLE LOCALE · ZÉRO TRANSMISSION · TRUST=0"
        serialBadge="SYS-OPS // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Système"
      >
        <ModuleCockpitLayout
          testId="system-stage-cockpit"
          leftRail={
            <aside className="knowledge-list-panel" data-testid="system-control-rail-panel">
              <ControlRail
                testId="system-stage-control-rail"
                title="SOUS-SYSTÈMES"
                items={controlRailItems}
                headerAction={
                  <button
                    type="button"
                    className="btn-copper-secondary btn-sm"
                    data-testid="system-refresh-btn"
                    onClick={loadSnapshot}
                    disabled={isLoading}
                    title="Actualiser la capture de télémétrie locale"
                  >
                    {isLoading ? 'ACTUALISATION…' : 'ACTUALISER'}
                  </button>
                }
                emptyStateText="Aucun sous-système disponible"
                ariaLabel="Liste des sous-systèmes"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="knowledge-center-panel" data-testid="system-crt-section">
                <CRTPanel
                  testId="system-stage-crt-panel"
                  title="TABLEAU DE TÉLÉMÉTRIE SYSTÈME"
                  status={isLoading ? 'LECTURE DES CAPTEURS…' : 'DONNÉES LOCALES À JOUR'}
                >
                  {error && (
                    <OperationNotice
                      testId="system-error"
                      message={`Télémétrie indisponible : ${error}`}
                      onRetry={loadSnapshot}
                    />
                  )}
                  <div className="industrial-module-editor-wrap">
                    {/* Source and Collection Timestamp Header Banner */}
                    <div className="crt-telemetry-header">
                      <div className="crt-header-cell">
                        <span className="crt-dim">SOURCE:</span>{' '}
                        <strong className="text-amber" data-testid="system-source-label">
                          {snapshot?.source ?? renderUnavailable()}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">HORODATAGE:</span>{' '}
                        <strong className="mono" data-testid="system-collected-at-label">
                          {snapshot?.collected_at ?? renderUnavailable()}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">MODE:</span>{' '}
                        <strong className="text-copper">
                          {snapshot?.is_simulated ? 'SIMULÉ / FALLBACK' : 'NATIF RUST SYSINFO'}
                        </strong>
                      </div>
                    </div>

                    {/* Subsystems Content Grid */}
                    <div className="system-subsystems-view">
                      {/* 1. CPU Section */}
                      {(selectedView === 'all' || selectedView === 'cpu') && (
                        <div className="system-telemetry-card" data-testid="system-cpu-section">
                          <div className="card-header">
                            <span className="card-title">⚡ PROCESSEUR (CPU)</span>
                            <span className="card-badge mono">
                              {snapshot?.cpu.usage_percent != null
                                ? `${snapshot.cpu.usage_percent.toFixed(1)}% CHARGE`
                                : renderUnavailable()}
                            </span>
                          </div>
                          <div className="system-details-grid mono">
                            <div>
                              <span className="dim">MODÈLE / MARQUE :</span>{' '}
                              <span>{snapshot?.cpu.brand ?? renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">NOMBRE DE CŒURS :</span>{' '}
                              <span>{snapshot?.cpu.core_count != null ? `${snapshot.cpu.core_count} cœurs` : renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">FRÉQUENCE :</span>{' '}
                              <span>{snapshot?.cpu.frequency_mhz != null ? `${snapshot.cpu.frequency_mhz} MHz` : renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">USAGE GLOBAL :</span>{' '}
                              <span className="text-copper">
                                {snapshot?.cpu.usage_percent != null ? `${snapshot.cpu.usage_percent.toFixed(2)}%` : renderUnavailable()}
                              </span>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* 2. Memory Section */}
                      {(selectedView === 'all' || selectedView === 'memory') && (
                        <div className="system-telemetry-card" data-testid="system-memory-section">
                          <div className="card-header">
                            <span className="card-title">🧠 MÉMOIRE VIVE (RAM) & SWAP</span>
                            <span className="card-badge mono">
                              {snapshot?.memory.usage_percent != null
                                ? `${snapshot.memory.usage_percent.toFixed(1)}% UTILISÉ`
                                : renderUnavailable()}
                            </span>
                          </div>
                          <div className="system-details-grid mono">
                            <div>
                              <span className="dim">RAM TOTALE :</span>{' '}
                              <span>{snapshot?.memory.total_mb != null ? `${snapshot.memory.total_mb} MiB` : renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">RAM UTILISÉE :</span>{' '}
                              <span>{snapshot?.memory.used_mb != null ? `${snapshot.memory.used_mb} MiB` : renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">RAM LIBRE :</span>{' '}
                              <span>{snapshot?.memory.free_mb != null ? `${snapshot.memory.free_mb} MiB` : renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">SWAP UTILISÉ / TOTAL :</span>{' '}
                              <span>
                                {snapshot?.swap.used_mb != null && snapshot?.swap.total_mb != null
                                  ? `${snapshot.swap.used_mb} / ${snapshot.swap.total_mb} MiB (${(snapshot.swap.usage_percent ?? 0).toFixed(1)}%)`
                                  : renderUnavailable()}
                              </span>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* 3. Disks Section */}
                      {(selectedView === 'all' || selectedView === 'disks') && (
                        <div className="system-telemetry-card" data-testid="system-disks-section">
                          <div className="card-header">
                            <span className="card-title">💾 VOLUMES DE STOCKAGE & DISQUES</span>
                            <span className="card-badge mono">{snapshot?.disks.length ?? 0} VOLUMES</span>
                          </div>
                          {(!snapshot?.disks || snapshot.disks.length === 0) ? (
                            <div className="knowledge-empty-state inline">
                              {renderUnavailable()}
                            </div>
                          ) : (
                            <div className="system-disks-table-wrap">
                              <table className="copper-table mono">
                                <thead>
                                  <tr>
                                    <th>MONTAGE</th>
                                    <th>NOM / TYPE</th>
                                    <th>TOTAL</th>
                                    <th>DISPO</th>
                                    <th>USAGE</th>
                                  </tr>
                                </thead>
                                <tbody>
                                  {snapshot.disks.map((d, i) => (
                                    <tr key={`${d.mount_point}-${i}`}>
                                      <td className="text-copper">{d.mount_point}</td>
                                      <td>{d.name} ({d.file_system})</td>
                                      <td>{d.total_mb} MiB</td>
                                      <td>{d.available_mb} MiB</td>
                                      <td>
                                        <span className={d.usage_percent > 85 ? 'text-amber' : ''}>
                                          {d.usage_percent.toFixed(1)}%
                                        </span>
                                      </td>
                                    </tr>
                                  ))}
                                </tbody>
                              </table>
                            </div>
                          )}
                        </div>
                      )}

                      {/* 4. OS Section */}
                      {(selectedView === 'all' || selectedView === 'os') && (
                        <div className="system-telemetry-card" data-testid="system-os-section">
                          <div className="card-header">
                            <span className="card-title">🐧 SYSTÈME D'EXPLOITATION & NOYAU</span>
                            <span className="card-badge mono">{snapshot?.os.host_name ?? 'LOCAL'}</span>
                          </div>
                          <div className="system-details-grid mono">
                            <div>
                              <span className="dim">DISTRIBUTION / OS :</span>{' '}
                              <span>{snapshot?.os.name ?? renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">VERSION NOYAU :</span>{' '}
                              <span>{snapshot?.os.kernel_version ?? renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">HÔTE RÉSEAU :</span>{' '}
                              <span>{snapshot?.os.host_name ?? renderUnavailable()}</span>
                            </div>
                            <div>
                              <span className="dim">TEMPS DE FONCTIONNEMENT :</span>{' '}
                              <span>
                                {snapshot?.os.uptime_seconds != null
                                  ? `${Math.floor(snapshot.os.uptime_seconds / 3600)}h ${Math.floor((snapshot.os.uptime_seconds % 3600) / 60)}m`
                                  : renderUnavailable()}
                              </span>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* 5. Process Summary Section */}
                      {(selectedView === 'all' || selectedView === 'processes') && (
                        <div className="system-telemetry-card" data-testid="system-processes-section">
                          <div className="card-header">
                            <span className="card-title">⚙️ SYNTHÈSE DES PROCESSUS LOCAUX</span>
                            <span className="card-badge mono">
                              {snapshot?.process_summary.total_processes != null
                                ? `${snapshot.process_summary.total_processes} PROCESSUS (${snapshot.process_summary.running_processes ?? 0} ACTIFS)`
                                : renderUnavailable()}
                            </span>
                          </div>

                          <div className="system-top-proc-split">
                            <div className="proc-sub-column">
                              <span className="proc-col-title mono">TOP UTILISATION CPU</span>
                              {(!snapshot?.process_summary.top_cpu_processes || snapshot.process_summary.top_cpu_processes.length === 0) ? (
                                <div className="text-dim mono p-2">{renderUnavailable()}</div>
                              ) : (
                                <ul className="proc-list mono">
                                  {snapshot.process_summary.top_cpu_processes.map((p) => (
                                    <li key={`cpu-${p.pid}`} className="proc-item">
                                      <span className="proc-pid">{p.pid}</span>
                                      <span className="proc-name">{p.name}</span>
                                      <span className="proc-stat text-copper">{p.cpu_usage_percent.toFixed(1)}%</span>
                                    </li>
                                  ))}
                                </ul>
                              )}
                            </div>

                            <div className="proc-sub-column">
                              <span className="proc-col-title mono">TOP UTILISATION MÉMOIRE</span>
                              {(!snapshot?.process_summary.top_memory_processes || snapshot.process_summary.top_memory_processes.length === 0) ? (
                                <div className="text-dim mono p-2">{renderUnavailable()}</div>
                              ) : (
                                <ul className="proc-list mono">
                                  {snapshot.process_summary.top_memory_processes.map((p) => (
                                    <li key={`mem-${p.pid}`} className="proc-item">
                                      <span className="proc-pid">{p.pid}</span>
                                      <span className="proc-name">{p.name}</span>
                                      <span className="proc-stat text-amber">{p.memory_mb} MiB</span>
                                    </li>
                                  ))}
                                </ul>
                              )}
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="system-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie système"
                items={[
                  {
                    id: 'system-telemetry-cpu',
                    label: 'USAGE CPU',
                    badge: `${cpuPercent.toFixed(1)}%`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>CHARGE : {cpuPercent.toFixed(1)}%</span>
                        <span>CŒURS : {snapshot?.cpu.core_count ?? 'N/A'}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'system-telemetry-mem',
                    label: 'USAGE MÉMOIRE',
                    badge: `${memPercent.toFixed(1)}%`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>UTILISÉ : {snapshot?.memory.used_mb ?? 'N/A'} MiB</span>
                        <span>TOTAL : {snapshot?.memory.total_mb ?? 'N/A'} MiB</span>
                      </div>
                    ),
                  },
                  {
                    id: 'system-telemetry-isolation',
                    label: 'CONTRÔLE NOYAU',
                    badge: 'TRUST=0',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>LECTURE SEULE STRICTE</span>
                        <span>ZÉRO MUTATION PROCESSUS</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone">
              <SystemMetadataRail
                testId="system-status-rail"
                title="SYS TELEMETRY"
                statusLabel={snapshot ? (snapshot.is_simulated ? 'SIMULATED' : 'LIVE RUST') : 'IDLE'}
                statusVariant={snapshot?.is_simulated ? 'idle' : 'active'}
                fields={[
                  { label: 'SOURCE', value: snapshot?.source ?? 'N/A' },
                  { label: 'TIMESTAMP', value: snapshot?.collected_at ?? 'N/A' },
                  { label: 'HOST', value: snapshot?.os.host_name ?? 'N/A' },
                  { label: 'OS', value: snapshot?.os.name ?? 'N/A' },
                  { label: 'KERNEL', value: snapshot?.os.kernel_version ?? 'N/A' },
                  { label: 'UPTIME', value: snapshot?.os.uptime_seconds != null ? `${snapshot.os.uptime_seconds} s` : 'N/A' },
                ]}
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="system-stage-gauge"
                  label="CHARGE CPU"
                  value={Math.round(cpuPercent)}
                  min={0}
                  max={100}
                  unit="%"
                  captionText={`${cpuPercent.toFixed(1)}%`}
                />
                <AnalogGauge
                  testId="system-gauge-memory"
                  label="MÉMOIRE RAM"
                  value={Math.round(memPercent)}
                  min={0}
                  max={100}
                  unit="%"
                  variant="amber"
                  captionText={`${memPercent.toFixed(1)}%`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
