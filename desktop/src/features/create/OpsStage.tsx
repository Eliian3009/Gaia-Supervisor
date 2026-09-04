import { useCallback, useEffect, useState } from 'react';
import {
  AutopilotPlan,
  CodeSymbol,
  DeployInventory,
  SensorsReport,
} from '../../types';
import { getTauriBackend } from '../../services/tauri';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  ModuleCockpitLayout,
  OperationNotice,
} from '../../components/industrial';

export interface OpsStageProps {
  onAuditLogUpdated?: () => void;
}

type OpsView = 'sensors' | 'deploy' | 'autopilot' | 'codegraph' | 'studio3d' | 'plugins';

export function OpsStage({ onAuditLogUpdated }: OpsStageProps) {
  const backend = getTauriBackend();
  const [view, setView] = useState<OpsView>('sensors');
  const [sensors, setSensors] = useState<SensorsReport | null>(null);
  const [deploy, setDeploy] = useState<DeployInventory | null>(null);
  const [plan, setPlan] = useState<AutopilotPlan | null>(null);
  const [goal, setGoal] = useState('');
  const [symbols, setSymbols] = useState<CodeSymbol[] | null>(null);
  const [codeGraphError, setCodeGraphError] = useState<string | null>(null);
  const [studio3d, setStudio3d] = useState<{
    uprojects: { name: string; path: string }[];
    mesh_exports: { path: string; format: string; size_mb: number | null }[];
    editor_bridge_implemented: boolean;
  } | null>(null);
  const [plugins, setPlugins] = useState<{
    name: string; version: string; description: string;
    tools: string[]; category_label?: string;
  }[] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [operationError, setOperationError] = useState<string | null>(null);

  const loadFor = useCallback(
    async (v: OpsView) => {
      setIsLoading(true);
      setOperationError(null);
      try {
        if (v === 'sensors' && !sensors) setSensors(await backend.collectSensorsReport());
        if (v === 'deploy' && !deploy) setDeploy(await backend.deployInventory());
        if (v === 'codegraph' && !symbols && !codeGraphError) {
          try {
            setSymbols(await backend.codeGraphScan());
          } catch (e) {
            setCodeGraphError(e instanceof Error ? e.message : String(e));
          }
        }
        if (v === 'studio3d' && !studio3d) setStudio3d(await backend.studio3dReport());
        if (v === 'plugins' && !plugins) {
          try {
            setPlugins(await backend.listPluginsRegistry());
          } catch (e) {
            console.warn('Plugins indisponibles:', e);
            setPlugins([]);
          }
        }
        onAuditLogUpdated?.();
      } catch (e) {
        setOperationError(e instanceof Error ? e.message : String(e));
      } finally {
        setIsLoading(false);
      }
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [backend, sensors, deploy, symbols, codeGraphError, studio3d, plugins]
  );

  useEffect(() => {
    loadFor(view);
  }, [view, loadFor]);

  const runAutopilot = async () => {
    if (!goal.trim()) return;
    setIsLoading(true);
    setOperationError(null);
    try {
      setPlan(await backend.autopilotPlan(goal.trim()));
      onAuditLogUpdated?.();
    } catch (e) {
      setOperationError(e instanceof Error ? e.message : String(e));
    } finally {
      setIsLoading(false);
    }
  };

  const controlRailItems = [
    { id: 'sensors', index: '01', icon: '👁', label: 'VISION / SENSE / WORLD', status: sensors ? 'RELEVÉ OK' : 'NON LANCÉ', active: view === 'sensors', onClick: () => setView('sensors') },
    { id: 'deploy', index: '02', icon: '📦', label: 'DEPLOY & FLEET', status: deploy ? `${deploy.artifacts.length} ART.` : 'NON LANCÉ', active: view === 'deploy', onClick: () => setView('deploy') },
    { id: 'autopilot', index: '03', icon: '🤖', label: 'AUTOPILOT (PROPOSE-ONLY)', status: plan ? `${plan.needs_confirmation_count} CONF.` : 'NON LANCÉ', active: view === 'autopilot', onClick: () => setView('autopilot') },
    { id: 'codegraph', index: '04', icon: '🕸', label: 'CODE GRAPH', status: symbols ? `${symbols.length} SYMBOLES` : codeGraphError ? 'NON DISPONIBLE' : 'NON LANCÉ', active: view === 'codegraph', onClick: () => setView('codegraph') },
    { id: 'studio3d', index: '05', icon: '🧊', label: '3D / UNREAL', status: studio3d ? `${studio3d.uprojects.length} PROJETS` : 'NON LANCÉ', active: view === 'studio3d', onClick: () => setView('studio3d') },
    { id: 'plugins', index: '06', icon: '🔌', label: 'PLUGINS', status: plugins ? `${plugins.length} MANIFEST(S)` : 'NON LANCÉ', active: view === 'plugins', onClick: () => setView('plugins') },
  ];

  return (
    <div className="ops-stage knowledge-stage" data-testid="ops-stage">
      <IndustrialFrame
        testId="ops-stage-frame"
        title="GAIA-OS · ORCHESTRATION & CAPTEURS"
        subtitle="LECTURE SEULE · AUTOPILOT PROPOSE-ONLY · TRUST=0"
        serialBadge="OPS // OFFLINE"
        statusText={isLoading ? 'MESURE...' : 'LOCAL'}
        ariaLabel="Orchestration et capteurs"
      >
        <ModuleCockpitLayout
          testId="ops-stage-cockpit"
          ariaLabel="Cockpit Orchestration"
          leftRail={
            <aside className="knowledge-list-panel">
              <ControlRail testId="ops-control-rail" title="OPS" items={controlRailItems} />
            </aside>
          }
          centerCockpit={
            <CRTPanel testId="ops-crt-panel" title={view.toUpperCase()}>

              {operationError && (
                <OperationNotice
                  testId="ops-error"
                  message={`Lecture impossible : ${operationError}`}
                  onRetry={() => loadFor(view)}
                />
              )}

              {view === 'sensors' && (
                <section data-testid="ops-sensors-section" className="mono">
                  {!sensors ? (
                    <p className="text-dim">NON DISPONIBLE</p>
                  ) : (
                    <dl className="kv mono">
                      <dt>SOURCE</dt><dd>{sensors.source}</dd>
                      <dt>CAMÉRAS DÉTECTÉES</dt>
                      <dd>{sensors.capture_devices.length ? sensors.capture_devices.map(c => c.name).join(', ') : 'NON DISPONIBLE'}</dd>
                      <dt>PÉRIPH. ENTRÉE</dt><dd>{sensors.input_devices_count ?? 'NON DISPONIBLE'}</dd>
                      <dt>BATTERIE</dt>
                      <dd>{sensors.battery_present ? `${sensors.battery_percent ?? '?'}%` : 'ABSENTE (PC fixe)'}</dd>
                      <dt>MONDE JOIGNABLE</dt>
                      <dd data-testid="world-reachable">{sensors.world_reachable ? 'OUI' : `NON — ${sensors.world_detail ?? ''}`}</dd>
                    </dl>
                  )}
                  <p className="mono text-dim">Aucune capture d'image, aucune donnée envoyée.</p>
                </section>
              )}

              {view === 'deploy' && (
                <section data-testid="ops-deploy-section" className="mono">
                  {!deploy ? (
                    <p className="text-dim">NON DISPONIBLE</p>
                  ) : (
                    <>
                      <dl className="kv mono">
                        <dt>ARTEFACTS</dt><dd>{deploy.artifacts.length}</dd>
                        <dt>DEPLOIEMENT EFFECTIF</dt>
                        <dd data-testid="deploy-implemented">
                          {deploy.deploy_implemented ? 'OUI' : 'NON DISPONIBLE — incrément Trust=0 futur'}
                        </dd>
                        <dt>CIBLES FLEET</dt><dd>{deploy.fleet_targets.length}</dd>
                      </dl>
                      {deploy.artifacts.map(a => (
                        <div key={a.path}>📦 {a.name} ({a.size_mb?.toFixed(1)} Mo)</div>
                      ))}
                    </>
                  )}
                </section>
              )}

              {view === 'autopilot' && (
                <section data-testid="ops-autopilot-section" className="mono">
                  <label>
                    <span className="dim">OBJECTIF :</span>{' '}
                    <input
                      type="text"
                      data-testid="autopilot-goal-input"
                      value={goal}
                      onChange={(e) => setGoal(e.target.value)}
                      placeholder="ex: vérifier l'état réseau"
                      className="stage-wide-input"
                    />
                  </label>
                  <button
                    type="button"
                    className="btn-action stage-block-action"
                    data-testid="autopilot-plan-button"
                    onClick={runAutopilot}
                    disabled={isLoading || !goal.trim()}
                  >
                    PLANIFIER (N'EXÉCUTE RIEN)
                  </button>
                  {plan && (
                    <ol data-testid="autopilot-plan">
                      {plan.steps.map(s => (
                        <li key={s.index}>
                          [{s.kind}] {s.description}
                          {s.kind === 'needs_confirmation' && <strong> — TRUST=0 requis</strong>}
                        </li>
                      ))}
                    </ol>
                  )}
                </section>
              )}

              {view === 'codegraph' && (
                <section data-testid="ops-codegraph-section" className="mono">
                  {codeGraphError && <p role="alert">🚫 {codeGraphError}</p>}
                  {!codeGraphError && !symbols && <p className="text-dim">SCAN...</p>}
                  {symbols && <p>{symbols.length} symboles détectés (20 premiers) :</p>}
                  {(symbols ?? []).slice(0, 20).map(s => (
                    <div key={`${s.file}:${s.line}:${s.name}`}>
                      [{s.kind}] {s.name} — {s.file}:{s.line}
                    </div>
                  ))}
                </section>
              )}

              {view === 'studio3d' && (
                <section data-testid="ops-studio3d-section" className="mono">
                  {!studio3d ? (
                    <p className="text-dim">NON DISPONIBLE</p>
                  ) : (
                    <>
                      <dl className="kv mono">
                        <dt>PROJETS UNREAL</dt><dd>{studio3d.uprojects.length}</dd>
                        <dt>EXPORTS MESH</dt><dd>{studio3d.mesh_exports.length}</dd>
                        <dt>PONT ÉDITEUR</dt>
                        <dd data-testid="editor-bridge">{studio3d.editor_bridge_implemented ? 'OUI' : 'NON DISPONIBLE — incrément futur'}</dd>
                      </dl>
                      {studio3d.uprojects.map(u => <div key={u.path}>🎮 {u.name} — {u.path}</div>)}
                    </>
                  )}
                </section>
              )}

              {view === 'plugins' && (
                <section data-testid="ops-plugins-section" className="mono">
                  {!plugins ? (
                    <p className="text-dim">SCAN...</p>
                  ) : plugins.length === 0 ? (
                    <p className="text-dim">AUCUN PLUGIN DÉTECTÉ</p>
                  ) : (
                    <>
                      {plugins.map(p => (
                        <div key={p.name} data-testid={`plugin-${p.name}`}>
                          🔌 <strong>{p.name}</strong> v{p.version}
                          {p.category_label && <span className="text-dim"> [{p.category_label}]</span>}
                          <br />
                          <span className="text-dim">{p.description}</span>
                          <br />
                          <span className="text-dim">outils : {p.tools.join(', ') || '—'} · exécutable dans ce runtime : NON (moteur Python absent)</span>
                        </div>
                      ))}
                    </>
                  )}
                </section>
              )}
            </CRTPanel>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
