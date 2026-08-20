import { ModuleMetadata, ProviderStatus } from '../../types';
import { AnalogVUWidget } from '../../components/copper-console/AnalogVUWidget';
import { CRTScreenWidget } from '../../components/copper-console/CRTScreenWidget';
import { Trust0StatusWidget } from '../../components/copper-console/Trust0StatusWidget';

export interface HubStageProps {
  modules: ModuleMetadata[];
  providers: ProviderStatus[];
  onSelectModule: (id: string) => void;
  onNewChat: () => void;
}

export function HubStage({
  modules,
  onSelectModule,
  onNewChat,
}: HubStageProps) {
  return (
    <div data-testid="hub-stage" className="hub-stage">
      <div className="stage-header">
        <h1 className="stage-title">Copper Console Command Center</h1>
        <p className="stage-desc">
          Universal command hub and system overview. Offline-first, Trust=0 architecture.
        </p>
      </div>

      {/* Top Telemetry & Supplementary Analog Gauges Grid */}
      <div className="hub-telemetry-grid">
        <CRTScreenWidget title="SYSTEM INTEGRITY" status="OPTIMAL">
          <div className="crt-system-grid">
            <div className="crt-line">
              <span className="crt-dim">KERNEL:</span> <span>GAIA-OS RUST V0.1.0</span>
            </div>
            <div className="crt-line">
              <span className="crt-dim">TRUST=0:</span> <span className="text-copper">ENFORCED</span>
            </div>
            <div className="crt-line">
              <span className="crt-dim">STORAGE:</span> <span>SQLITE WAL (ISOLATED)</span>
            </div>
            <div className="crt-line">
              <span className="crt-dim">VAULT:</span> <span>OS KEYCHAIN LINKED</span>
            </div>
          </div>
        </CRTScreenWidget>

        <div className="hub-vu-card">
          <AnalogVUWidget label="Memory Load" value={34} unit="%" variant="copper" />
          <AnalogVUWidget label="Local Engine" value={100} unit="%" variant="emerald" />
        </div>

        <Trust0StatusWidget active={true} pendingDraftsCount={0} mode="strict" />
      </div>

      {/* Module Overview Grid */}
      <div className="hub-modules-section">
        <h2 className="section-title">Registered System Modules</h2>
        <div className="modules-card-grid">
          {modules.map((mod) => (
            <div
              key={mod.id}
              className={`module-action-card ${mod.enabled ? 'enabled' : 'disabled'}`}
              onClick={() => mod.enabled && onSelectModule(mod.id)}
              role="button"
              tabIndex={0}
              aria-label={`Open ${mod.name}`}
            >
              <div className="card-top">
                <span className="module-title">{mod.name}</span>
                <span className={`status-pill ${mod.enabled ? 'pill-active' : 'pill-disabled'}`}>
                  {mod.enabled ? 'ACTIVE' : 'LOCKED'}
                </span>
              </div>
              <p className="module-description">{mod.description}</p>
              <div className="card-footer">
                <span className="module-version">v{mod.version}</span>
                <span className="card-action-hint">Launch →</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Launch & Actions */}
      <div className="hub-actions-section">
        <h2 className="section-title">Quick Actions</h2>
        <div className="quick-actions-bar">
          <button
            type="button"
            className="btn-copper-primary"
            onClick={onNewChat}
          >
            + Start New Chat Session
          </button>
          <button
            type="button"
            className="btn-copper-secondary"
            onClick={() => onSelectModule('chat')}
          >
            Open Chat Module
          </button>
        </div>
      </div>
    </div>
  );
}
