import { useCallback, useEffect, useState } from 'react';
import { HealthDiagnostic, HealthStatus, SubsystemKind } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { SanteMetadataRail } from './SanteMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
  OperationNotice,
} from '../../components/industrial';

export interface SanteStageProps {
  onAuditLogUpdated?: () => void;
}

type SanteFilter = 'all' | SubsystemKind;

export function SanteStage({ onAuditLogUpdated }: SanteStageProps) {
  const backend = getTauriBackend();
  const [diagnostic, setDiagnostic] = useState<HealthDiagnostic | null>(null);
  const [selectedFilter, setSelectedFilter] = useState<SanteFilter>('all');
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runDiagnostic = useCallback(async () => {
    setIsRunning(true);
    setError(null);
    try {
      const diag = await backend.runLocalDiagnostic();
      setDiagnostic(diag);
      onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsRunning(false);
    }
  }, [backend]);

  useEffect(() => {
    runDiagnostic();
  }, [runDiagnostic]);

  const statusVariantMap: Record<HealthStatus, 'active' | 'degraded' | 'critical' | 'idle'> = {
    normal: 'active',
    degraded: 'degraded',
    critical: 'critical',
  };

  const statusScoreMap: Record<HealthStatus, number> = {
    normal: 100,
    degraded: 65,
    critical: 20,
  };

  const currentStatus = diagnostic?.status ?? 'normal';
  const healthScore = statusScoreMap[currentStatus];

  const issues = diagnostic?.issues ?? [];
  const guidance = diagnostic?.remediation_guidance ?? [];

  const filteredIssues = selectedFilter === 'all'
    ? issues
    : issues.filter((i) => i.subsystem === selectedFilter);

  const filteredGuidance = selectedFilter === 'all'
    ? guidance
    : guidance.filter((g) => g.subsystem === selectedFilter);

  const controlRailItems = [
    {
      id: 'all',
      index: '01',
      icon: '🩺',
      label: 'BILAN COMPLET',
      status: currentStatus.toUpperCase(),
      active: selectedFilter === 'all',
      onClick: () => setSelectedFilter('all'),
    },
    {
      id: 'cpu',
      index: '02',
      icon: '⚡',
      label: 'SANTÉ CPU',
      status: issues.some((i) => i.subsystem === 'cpu') ? 'ALERTE' : 'NOMINAL',
      active: selectedFilter === 'cpu',
      onClick: () => setSelectedFilter('cpu'),
    },
    {
      id: 'memory',
      index: '03',
      icon: '🧠',
      label: 'SANTÉ MÉMOIRE',
      status: issues.some((i) => i.subsystem === 'memory') ? 'ALERTE' : 'NOMINAL',
      active: selectedFilter === 'memory',
      onClick: () => setSelectedFilter('memory'),
    },
    {
      id: 'disk',
      index: '04',
      icon: '💾',
      label: 'SANTÉ DISQUES',
      status: issues.some((i) => i.subsystem === 'disk') ? 'ALERTE' : 'NOMINAL',
      active: selectedFilter === 'disk',
      onClick: () => setSelectedFilter('disk'),
    },
    {
      id: 'os',
      index: '05',
      icon: '🐧',
      label: 'SANTÉ NOYAU OS',
      status: issues.some((i) => i.subsystem === 'os') ? 'ALERTE' : 'NOMINAL',
      active: selectedFilter === 'os',
      onClick: () => setSelectedFilter('os'),
    },
    {
      id: 'process',
      index: '06',
      icon: '⚙️',
      label: 'SANTÉ PROCESSUS',
      status: issues.some((i) => i.subsystem === 'process') ? 'ALERTE' : 'NOMINAL',
      active: selectedFilter === 'process',
      onClick: () => setSelectedFilter('process'),
    },
    {
      id: 'collector',
      index: '07',
      icon: '📡',
      label: 'SANTÉ CAPTEURS',
      status: issues.some((i) => i.subsystem === 'collector') ? 'ALERTE' : 'NOMINAL',
      active: selectedFilter === 'collector',
      onClick: () => setSelectedFilter('collector'),
    },
  ];

  return (
    <div className="sante-stage knowledge-stage" data-testid="sante-stage">
      <IndustrialFrame
        testId="sante-stage-frame"
        title="GAIA-OS · CENTRE DE SANTÉ & DIAGNOSTIC"
        subtitle="ÉVALUATION DES RÈGLES DE SANTÉ · CLASSIFICATION DES ÉTATS · REMÉDIATION LECTURE SEULE"
        serialBadge="HEALTH-OPS // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Santé"
      >
        <ModuleCockpitLayout
          testId="sante-stage-cockpit"
          leftRail={
            <aside className="knowledge-list-panel" data-testid="sante-control-rail-panel">
              <ControlRail
                testId="sante-stage-control-rail"
                title="DIAGNOSTIC SECTEURS"
                items={controlRailItems}
                headerAction={
                  <button
                    type="button"
                    className="btn-copper-secondary btn-sm"
                    data-testid="sante-refresh-btn"
                    onClick={runDiagnostic}
                    disabled={isRunning}
                    title="Exécuter une nouvelle évaluation de diagnostic local"
                  >
                    {isRunning ? 'ÉVALUATION…' : 'RÉ-ÉVALUER'}
                  </button>
                }
                emptyStateText="Aucun sous-système disponible"
                ariaLabel="Liste des sous-systèmes de santé"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="knowledge-center-panel" data-testid="sante-crt-section">
                <CRTPanel
                  testId="sante-stage-crt-panel"
                  title="RAPPORT DIAGNOSTIC DE SANTÉ SYSTÈME"
                  status={isRunning ? 'DIAGNOSTIC EN COURS…' : `ÉTAT : ${currentStatus.toUpperCase()}`}
                  variant={currentStatus === 'critical' ? 'amber' : 'copper'}
                >
                  {error && (
                    <OperationNotice
                      testId="sante-error"
                      message={`Diagnostic indisponible : ${error}`}
                      onRetry={runDiagnostic}
                    />
                  )}
                  <div className="industrial-module-editor-wrap">
                    {/* Diagnostic Source and Timestamp Header Banner */}
                    <div className="crt-telemetry-header">
                      <div className="crt-header-cell">
                        <span className="crt-dim">SOURCE:</span>{' '}
                        <strong className="text-amber" data-testid="sante-source-label">
                          {diagnostic?.source ?? 'gaia-health-rules'}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">ÉVALUÉ LE:</span>{' '}
                        <strong className="mono" data-testid="sante-evaluated-at-label">
                          {diagnostic?.evaluated_at ?? 'N/A'}
                        </strong>
                      </div>
                      <div className="crt-header-cell">
                        <span className="crt-dim">STATUT GLOBAL:</span>{' '}
                        <span
                          className={`knowledge-status-pill ${statusVariantMap[currentStatus]}`}
                          data-testid="sante-status-badge"
                        >
                          {currentStatus.toUpperCase()}
                        </span>
                      </div>
                    </div>

                    {/* Primary Diagnostic Content */}
                    <div className="sante-diagnostic-content">
                      {/* Section 1: Detected Issues / Anomalies */}
                      <div className="sante-issues-section">
                        <div className="card-header">
                          <span className="card-title">⚠️ ANOMALIES & DÉPASSEMENTS DE SEUILS</span>
                          <span className="card-badge mono">{filteredIssues.length} PROBLÈMES DÉTECTÉS</span>
                        </div>

                        {filteredIssues.length === 0 ? (
                          <div className="knowledge-empty-state inline">
                            <span className="text-emerald mono font-bold">
                              ✓ Aucun dépassement de seuil ni anomalie critique détectée sur ce périmètre.
                            </span>
                          </div>
                        ) : (
                          <ul className="sante-issues-list mono" data-testid="sante-issues-list">
                            {filteredIssues.map((issue, idx) => (
                              <li key={`issue-${idx}`} className={`sante-issue-item severity-${issue.severity}`}>
                                <div className="issue-main">
                                  <span className="issue-subsystem text-copper font-bold">[{issue.subsystem.toUpperCase()}]</span>{' '}
                                  <span className="issue-msg">{issue.message}</span>
                                </div>
                                <div className="issue-metrics text-dim">
                                  {issue.metric_value && <span>Valeur mesurée : <strong className="text-amber">{issue.metric_value}</strong></span>}
                                  {issue.threshold && <span>Seuil limite : <strong>{issue.threshold}</strong></span>}
                                  <span>Sévérité : <strong className="text-copper">{issue.severity.toUpperCase()}</strong></span>
                                </div>
                              </li>
                            ))}
                          </ul>
                        )}
                      </div>

                      {/* Section 2: Safe Read-Only Remediation Guidance */}
                      <div className="sante-guidance-section">
                        <div className="card-header">
                          <span className="card-title">📋 CONSEILS DE REMÉDIATION SÉCURISÉE (LECTURE SEULE)</span>
                          <span className="card-badge mono">GUIDANCE NON-MUTANTE</span>
                        </div>

                        <ul className="sante-guidance-list mono" data-testid="sante-guidance-list">
                          {filteredGuidance.length === 0 ? (
                            <li className="knowledge-empty-state inline">
                              Tous les indicateurs sont nominaux. Aucune action manuelle requise.
                            </li>
                          ) : (
                            filteredGuidance.map((g, idx) => (
                              <li key={`guidance-${idx}`} className="sante-guidance-item">
                                <div className="guidance-prefix text-copper font-bold">
                                  [{g.subsystem.toUpperCase()}]
                                </div>
                                <div className="guidance-text">
                                  {g.suggestion}
                                </div>
                                <div className="guidance-safety-tag text-emerald">
                                  {g.is_safe_read_only ? '✓ LECTURE SEULE SÛRE' : 'ACTION SYSTÈME'}
                                </div>
                              </li>
                            ))
                          )}
                        </ul>
                      </div>
                    </div>
                  </div>
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="sante-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie de santé"
                items={[
                  {
                    id: 'sante-telemetry-status',
                    label: 'INDICE DE SANTÉ',
                    badge: `${healthScore}%`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>INDICE : {healthScore}%</span>
                        <span>CLASSE : {currentStatus.toUpperCase()}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'sante-telemetry-issues',
                    label: 'TOTAL ANOMALIES',
                    badge: `${issues.length} ACTIVES`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>DÉGRADÉES : {issues.filter((i) => i.severity === 'degraded').length}</span>
                        <span>CRITIQUES : {issues.filter((i) => i.severity === 'critical').length}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'sante-telemetry-policy',
                    label: 'POLITIQUE REMÉDIATION',
                    badge: 'TRUST=0',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>ZÉRO AUTO-RÉPARATION</span>
                        <span>GUIDAGE MANUEL CONSEILLÉ</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone" data-testid="sante-diagnostic-inspector">
              <SanteMetadataRail
                testId="sante-status-rail"
                title="AUDIT SANTÉ"
                statusLabel={currentStatus.toUpperCase()}
                statusVariant={statusVariantMap[currentStatus]}
                fields={[
                  { label: 'ÉTAT', value: currentStatus.toUpperCase() },
                  { label: 'ÉVALUÉ LE', value: diagnostic?.evaluated_at ?? 'N/D' },
                  { label: 'SOURCE', value: diagnostic?.source ?? 'N/D' },
                  { label: 'ANOMALIES', value: String(issues.length) },
                  { label: 'CONSEILS', value: String(guidance.length) },
                  { label: 'POLITIQUE', value: 'LECTURE SEULE (SANS RÉPARATION)' },
                ]}
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="sante-stage-gauge"
                  label="SCORE SANTÉ"
                  value={healthScore}
                  min={0}
                  max={100}
                  unit="%"
                  variant={currentStatus === 'normal' ? 'emerald' : currentStatus === 'degraded' ? 'amber' : 'copper'}
                  captionText={`${healthScore}%`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
