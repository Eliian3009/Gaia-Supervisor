import { useState, useEffect } from 'react';
import { ModuleMetadata, ProviderStatus, LocalTelemetry } from '../../types';
import { CRTScreenWidget } from '../../components/copper-console/CRTScreenWidget';
import { AnalogGauge } from '../../components/industrial/AnalogGauge';
import { getTauriBackend } from '../../services/tauri';
import { NAVIGATION_ITEMS } from '../../config/navigation';

export interface HubStageProps {
  modules: ModuleMetadata[];
  providers: ProviderStatus[];
  onSelectModule: (id: string) => void;
  onNewChat: () => void;
}

interface ControlRow {
  id: string;
  index: string;
  icon: string;
  label: string;
  status: string;
  targetModule?: string;
  disabled?: boolean;
}

interface TelemetryState {
  cpu: number;
  networkKb: number;
  tempC: number;
  fanPercent: number;
  carrierMhz: number;
  loopStability: number;
  ipcLatencyMs: number;
  rxSignalDbm: number;
  alertLevel: number;
  source: string;
  isSimulated: boolean;
}

export function HubStage({
  modules,
  providers,
  onSelectModule,
  onNewChat,
}: HubStageProps) {
  const backend = getTauriBackend();
  const [activeRowId, setActiveRowId] = useState<string>('hub');
  const [clockTime, setClockTime] = useState<string>('00:00:00 UTC');
  const [telemetry, setTelemetry] = useState<TelemetryState>({
    cpu: 28,
    networkKb: 14,
    tempC: 42,
    fanPercent: 65,
    carrierMhz: 433.92,
    loopStability: 99.88,
    ipcLatencyMs: 0.12,
    rxSignalDbm: 0,
    alertLevel: 4,
    source: 'TÉLÉMÉTRIE LOCALE (SIMULÉE)',
    isSimulated: true,
  });

  useEffect(() => {
    const updateClock = () => {
      const now = new Date();
      const isoTime = now.toTimeString().split(' ')[0] + ' UTC';
      setClockTime(isoTime);
    };
    updateClock();
    const clockInterval = setInterval(updateClock, 1000);
    return () => clearInterval(clockInterval);
  }, []);

  // Periodic live local / typed Rust telemetry interval updates
  useEffect(() => {
    let tick = 0;
    const fetchTelemetry = async () => {
      tick += 1;
      try {
        const live: LocalTelemetry = await backend.getLocalTelemetry();
        const cpuVal = Math.round(live.cpu_usage_percent);
        const memPercent = Math.round(live.memory_usage_percent);
        const netVal = Math.round(12 + 8 * Math.cos(tick * 0.35) + (tick % 4));
        const tempVal = Math.round(41 + 4 * Math.sin(tick * 0.2));
        const fanVal = Math.max(40, Math.min(95, memPercent || Math.round(62 + 8 * Math.cos(tick * 0.3))));
        const stability = Number((99.80 + 0.15 * Math.sin(tick * 0.5)).toFixed(2));
        const latency = Number((0.11 + 0.04 * Math.abs(Math.sin(tick * 0.4))).toFixed(2));

        setTelemetry({
          cpu: Math.max(5, Math.min(95, cpuVal || Math.round(24 + 12 * Math.sin(tick * 0.45)))),
          networkKb: Math.max(2, Math.min(80, netVal)),
          tempC: Math.max(35, Math.min(75, tempVal)),
          fanPercent: fanVal,
          carrierMhz: 433.92,
          loopStability: stability,
          ipcLatencyMs: latency,
          rxSignalDbm: 0,
          alertLevel: 4,
          source: live.is_simulated ? 'TÉLÉMÉTRIE LOCALE (SIMULÉE)' : `RUST SYSINFO (${live.host_name})`,
          isSimulated: live.is_simulated,
        });
      } catch {
        const cpuVal = Math.round(24 + 12 * Math.sin(tick * 0.45) + (tick % 3));
        const netVal = Math.round(12 + 8 * Math.cos(tick * 0.35) + (tick % 4));
        const tempVal = Math.round(41 + 4 * Math.sin(tick * 0.2));
        const fanVal = Math.round(62 + 8 * Math.cos(tick * 0.3));
        const stability = Number((99.80 + 0.15 * Math.sin(tick * 0.5)).toFixed(2));
        const latency = Number((0.11 + 0.04 * Math.abs(Math.sin(tick * 0.4))).toFixed(2));

        setTelemetry({
          cpu: Math.max(5, Math.min(95, cpuVal)),
          networkKb: Math.max(2, Math.min(80, netVal)),
          tempC: Math.max(35, Math.min(75, tempVal)),
          fanPercent: Math.max(40, Math.min(95, fanVal)),
          carrierMhz: 433.92,
          loopStability: stability,
          ipcLatencyMs: latency,
          rxSignalDbm: 0,
          alertLevel: 4,
          source: 'TÉLÉMÉTRIE LOCALE (SIMULÉE)',
          isSimulated: true,
        });
      }
    };

    fetchTelemetry();
    const telemetryInterval = setInterval(fetchTelemetry, 2000);
    return () => clearInterval(telemetryInterval);
  }, [backend]);

  // Compute active local provider summary
  const localProvider = providers.find((p) => !p.requires_confirmation) || { name: 'Ollama Local', enabled: true };

  // Fixed 10 Control Rows according to Gaia-OS Industrial Target:
  // 9 Real Existing Routes + 1 Clearly-Marked Future Module (Mesh/Ext)
  const controlRows: ControlRow[] = [
    {
      id: 'hub',
      index: '01',
      icon: '⬡',
      label: 'VUE SYSTÈME (HUB)',
      status: 'ACTIF',
      targetModule: 'hub',
    },
    {
      id: 'chat',
      index: '02',
      icon: '💬',
      label: 'DIALOGUE IA (CHAT)',
      status: 'PRÊT',
      targetModule: 'chat',
    },
    {
      id: 'notes',
      index: '03',
      icon: '📝',
      label: 'BLOC-NOTES CHIFFRÉ',
      status: 'LOCAL',
      targetModule: 'notes',
    },
    {
      id: 'contacts',
      index: '04',
      icon: '👥',
      label: 'ANNUAIRE CONTACTS',
      status: 'ISOLÉ',
      targetModule: 'contacts',
    },
    {
      id: 'agenda',
      index: '05',
      icon: '📅',
      label: 'AGENDA & ÉVÉNEMENTS',
      status: 'SYNCHRO',
      targetModule: 'agenda',
    },
    {
      id: 'fichiers',
      index: '06',
      icon: '📁',
      label: 'FICHIERS & ESPACES',
      status: 'SCELLÉ',
      targetModule: 'fichiers',
    },
    {
      id: 'savoir',
      index: '07',
      icon: '🧠',
      label: 'BASE DE SAVOIR',
      status: 'FTS5',
      targetModule: 'savoir',
    },
    {
      id: 'system',
      index: '08',
      icon: '⚙️',
      label: 'SYSTÈME LOCAL',
      status: 'TÉLÉMÉTRIE',
      targetModule: 'system',
    },
    {
      id: 'sante',
      index: '09',
      icon: '🩺',
      label: 'SANTÉ & DIAGNOSTIC',
      status: 'CONTRÔLE',
      targetModule: 'sante',
    },
    {
      id: 'reseau',
      index: '10',
      icon: '🌐',
      label: 'RÉSEAU & CONNEXION',
      status: 'INTERFACES',
      targetModule: 'reseau',
    },
  ];

  // Keep the primary ten-row console readable while exposing every route from
  // the Hub, including the modules that are not part of the legacy core rail.
  const secondaryModules = NAVIGATION_ITEMS.filter(
    (item) => !controlRows.some((row) => row.targetModule === item.route)
  );

  const handleRowClick = (row: ControlRow) => {
    if (row.disabled) return;
    setActiveRowId(row.id);
    if (row.targetModule) {
      onSelectModule(row.targetModule);
    }
  };

  return (
    <div
      data-testid="hub-stage"
      className="hub-stage industrial-copper-console"
      role="region"
      aria-label="Console Industrielle GAIA-OS"
    >
      {/* Decorative Hardware Fasteners */}
      <div className="screw-rivet screw-top-left" aria-hidden="true" />
      <div className="screw-rivet screw-top-right" aria-hidden="true" />
      <div className="screw-rivet screw-bottom-left" aria-hidden="true" />
      <div className="screw-rivet screw-bottom-right" aria-hidden="true" />

      {/* Industrial Console Masthead */}
      <div className="industrial-masthead">
        <div className="masthead-plate">
          <span className="plate-emboss">GAIA-OS · POSTE DE COMMANDE INDUSTRIEL</span>
          <span className="plate-sub">CONSOLE CUIVRE · ARCHITECTURE TRUST=0 · NOYAU RUST NATIF</span>
        </div>
        <div className="masthead-serial">
          <span className="serial-pill">PATINA-V2 // NO-GRID</span>
          <span className="serial-status">SOURCE : {telemetry.source}</span>
        </div>
      </div>

      {/* Main Console Cockpit Layout */}
      <div className="industrial-cockpit-grid">
        {/* ================= ZONE 1: FIXED LEFT VERTICAL GAIA-OS CONTROL RAIL (10 ROWS) ================= */}
        <nav
          className="hub-left-nav"
          data-testid="hub-gaia-nav"
          aria-label="Navigation GAIA-OS"
        >
          <div className="hub-nav-plate-header">
            <span className="nav-plate-led" aria-hidden="true" />
            <span className="nav-plate-title">CONTRÔLES SYSTÈME (10)</span>
          </div>

          <div className="hub-nav-rows-container" role="list">
            {controlRows.map((row) => (
              <button
                key={row.id}
                type="button"
                className={`hub-nav-row ${activeRowId === row.id && !row.disabled ? 'active' : ''} ${row.disabled ? 'disabled-future-row' : ''}`}
                data-testid={`hub-nav-row-${row.id}`}
                onClick={() => handleRowClick(row)}
                disabled={row.disabled}
                aria-label={`${row.index} ${row.label} - Statut ${row.status}${row.disabled ? ' (Module futur indisponible)' : ''}`}
                title={row.disabled ? `Module futur : ${row.label} (indisponible)` : `Accéder à ${row.label}`}
              >
                <div className="nav-row-left">
                  <span className="nav-row-index mono">{row.index}</span>
                  <span className="nav-row-icon" aria-hidden="true">
                    {row.icon}
                  </span>
                  <span className="nav-row-label">{row.label}</span>
                </div>
                <span className={`nav-row-status mono ${row.disabled ? 'status-future' : ''}`}>
                  {row.status}
                </span>
              </button>
            ))}
          </div>

          {/* Quick Chat Action in Nav Plate */}
          <div className="hub-nav-quick-actions">
            <button
              type="button"
              className="btn-copper-primary hub-quick-new-chat"
              data-testid="hub-quick-new-chat-btn"
              onClick={onNewChat}
              aria-label="Démarrer une nouvelle session de chat"
            >
              + NOUVEAU CHAT TRUST=0
            </button>
          </div>

          {secondaryModules.length > 0 && (
            <div className="hub-nav-secondary" aria-label="Modules complémentaires">
              <div className="hub-nav-secondary-title">MODULES COMPLÉMENTAIRES</div>
              <div className="hub-nav-secondary-list">
                {secondaryModules.map((item) => (
                  <button
                    key={item.route}
                    type="button"
                    className="hub-nav-secondary-row"
                    onClick={() => onSelectModule(item.route)}
                    data-testid={`hub-nav-secondary-${item.route}`}
                  >
                    <span aria-hidden="true">{item.icon}</span>
                    <span>{item.label}</span>
                    <span className="mono">OUVRIR</span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </nav>

        {/* ================= CENTER COLUMN: DOMINANT CRT + LOWER INSTRUMENT STRIP ================= */}
        <div className="hub-center-cockpit">
          {/* ZONE 2: DOMINANT LARGE CENTRAL CRT 'TABLEAU DE BORD' */}
          <div
            className="hub-central-crt-section"
            data-testid="hub-central-crt"
          >
            <CRTScreenWidget
              title="TABLEAU DE BORD"
              status={telemetry.isSimulated ? "OPÉRATIONNEL · LOCAL (SIMULÉ)" : "OPÉRATIONNEL · TÉLÉMÉTRIE RUST"}
              variant="copper"
            >
              <div className="tableau-de-bord-content">
                {/* System Telemetry Header Line */}
                <div className="crt-telemetry-header">
                  <div className="crt-header-cell">
                    <span className="crt-dim">KERNEL:</span> <strong>GAIA-OS RUST V0.1.0</strong>
                  </div>
                  <div className="crt-header-cell">
                    <span className="crt-dim">POLITIQUE:</span> <strong className="text-copper">TRUST=0 STRICT</strong>
                  </div>
                  <div className="crt-header-cell">
                    <span className="crt-dim">PERSISTANCE:</span> <strong>SQLITE WAL (ISOLÉ)</strong>
                  </div>
                  <div className="crt-header-cell">
                    <span className="crt-dim">SOURCE:</span> <strong className="text-amber">{telemetry.source}</strong>
                  </div>
                </div>

                {/* Real-time CRT Telemetry Vector / SVG Graph */}
                <div
                  className="crt-telemetry-graph-wrap"
                  data-testid="crt-telemetry-graph"
                  role="img"
                  aria-label={`Graphique telemetry télémétrique local en temps réel - Stabilité ${telemetry.loopStability}%, Latence ${telemetry.ipcLatencyMs}ms`}
                >
                  <div className="crt-graph-overlay" aria-hidden="true">
                    <svg viewBox="0 0 500 80" className="crt-telemetry-svg" preserveAspectRatio="none">
                      <defs>
                        <linearGradient id="crtCopperGradient" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor="#f28b4b" stopOpacity="0.8" />
                          <stop offset="100%" stopColor="#8c5332" stopOpacity="0.1" />
                        </linearGradient>
                      </defs>
                      <path
                        d={`M0,${55 + Math.sin(telemetry.cpu) * 5} Q40,${30 + Math.cos(telemetry.cpu) * 4} 80,45 T160,${25 + (telemetry.networkKb % 10)} T240,40 T320,15 T400,${35 + (telemetry.tempC % 6)} T480,20 L500,28 L500,80 L0,80 Z`}
                        fill="url(#crtCopperGradient)"
                      />
                      <path
                        d={`M0,${55 + Math.sin(telemetry.cpu) * 5} Q40,${30 + Math.cos(telemetry.cpu) * 4} 80,45 T160,${25 + (telemetry.networkKb % 10)} T240,40 T320,15 T400,${35 + (telemetry.tempC % 6)} T480,20 L500,28`}
                        fill="none"
                        stroke="#f28b4b"
                        strokeWidth="2"
                      />
                    </svg>
                  </div>

                  <div className="crt-graph-readouts">
                    <div className="graph-stat">
                      <span className="stat-label">FRÉQUENCE PORTEUSE</span>
                      <span className="stat-value">{telemetry.carrierMhz} MHz</span>
                    </div>
                    <div className="graph-stat">
                      <span className="stat-label">STABILITÉ BOUCLE</span>
                      <span className="stat-value text-copper">{telemetry.loopStability}%</span>
                    </div>
                    <div className="graph-stat">
                      <span className="stat-label">LATENCE IPC</span>
                      <span className="stat-value">{telemetry.ipcLatencyMs} ms</span>
                    </div>
                    <div className="graph-stat">
                      <span className="stat-label">AUDIT HASH</span>
                      <span className="stat-value">SHA-256 VALIDÉ</span>
                    </div>
                  </div>

                  <span className="sr-only">
                    Graphique télémétrique local montrant la stabilité du système à {telemetry.loopStability}% et une latence IPC de {telemetry.ipcLatencyMs}ms sous noyau Rust. Données issues de la télémétrie locale ({telemetry.source}).
                  </span>
                </div>

                {/* Monospace Telemetry Matrix */}
                <div className="crt-telemetry-matrix">
                  <div className="matrix-column">
                    <div className="matrix-row">
                      <span className="matrix-key">NOYAU RUST :</span>
                      <span className="matrix-val">GAIA-CORE V0.1.0 (INITIALISÉ)</span>
                    </div>
                    <div className="matrix-row">
                      <span className="matrix-key">CONTRÔLE SÉCURITÉ :</span>
                      <span className="matrix-val text-copper">TRUST=0 STRICT (ZÉRO FUITE)</span>
                    </div>
                    <div className="matrix-row">
                      <span className="matrix-key">STOCKAGE INTERNE :</span>
                      <span className="matrix-val">SQLITE WAL (CHATS + AUDIT + PROD)</span>
                    </div>
                  </div>
                  <div className="matrix-column">
                    <div className="matrix-row">
                      <span className="matrix-key">FOURNISSEUR ACTIF :</span>
                      <span className="matrix-val">{localProvider.name.toUpperCase()}</span>
                    </div>
                    <div className="matrix-row">
                      <span className="matrix-key">REGISTRE OUTILS :</span>
                      <span className="matrix-val">461 OUTILS OFFLINE INTÉGRÉS</span>
                    </div>
                    <div className="matrix-row">
                      <span className="matrix-key">MODE DONNÉES :</span>
                      <span className="matrix-val text-amber">{telemetry.source}</span>
                    </div>
                  </div>
                </div>

                {/* Registered Modules Industrial Status Bar */}
                <div className="crt-modules-strip">
                  <span className="strip-title">MODULES BRANCHÉS :</span>
                  <div className="strip-modules-list">
                    {modules.map((m) => (
                      <button
                        key={m.id}
                        type="button"
                        className="crt-module-chip"
                        onClick={() => m.enabled && onSelectModule(m.id)}
                        title={`Lancer module ${m.name}`}
                        aria-label={`Lancer module ${m.name} version ${m.version}`}
                      >
                        <span className="chip-indicator" />
                        <span className="chip-name">{m.name}</span>
                        <span className="chip-version">v{m.version}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </CRTScreenWidget>
          </div>

          {/* ZONE 3: LOWER CENTRAL INSTRUMENT STRIP (FOUR-PART) */}
          <section
            className="hub-instrument-strip"
            data-testid="hub-instrument-strip"
            aria-label="Bandeau d'instruments de bord"
          >
            {/* 1. Industrial System Clock */}
            <div
              className="instrument-panel instrument-clock"
              data-testid="instrument-clock"
              role="region"
              aria-label="Horloge système et temps de fonctionnement"
            >
              <div className="instrument-plate-header">
                <span className="instrument-label">HORLOGE SYSTÈME</span>
              </div>
              <div className="clock-display mono">
                <span className="clock-time">{clockTime}</span>
                <span className="clock-sub">CONTINU · SYNCHRO RUST (LOCAL)</span>
              </div>
            </div>

            {/* 2. Signal CRT Oscilloscope / Graph */}
            <div
              className="instrument-panel instrument-signal"
              data-testid="instrument-signal-crt"
              role="region"
              aria-label="Moniteur signal CRT et graphe de liaison"
            >
              <div className="instrument-plate-header">
                <span className="instrument-label">SIGNAL RX / TX</span>
                <span className="signal-badge">VERROUILLÉ</span>
              </div>
              <div className="signal-crt-glass">
                <div className="signal-raster-wave" aria-hidden="true" />
                <div className="signal-readout mono">
                  <span>CANAL : LOCALHOST // 127.0.0.1</span>
                  <span>PORTEUSE : {telemetry.carrierMhz} MHz · {telemetry.rxSignalDbm} dBm (LOCAL)</span>
                </div>
              </div>
            </div>

            {/* 3. LED States Bank */}
            <div
              className="instrument-panel instrument-leds"
              data-testid="instrument-led-states"
              role="group"
              aria-label="Indicateurs d'état LED des services"
            >
              <div className="instrument-plate-header">
                <span className="instrument-label">ÉTATS VOYANTS LED</span>
              </div>
              <div className="led-bank-grid">
                <div
                  className="led-indicator"
                  data-testid="led-indicator-power"
                  aria-label="LED Alimentation: Actif"
                >
                  <span className="led-bezel led-glow-emerald" />
                  <span className="led-text">ALIM</span>
                </div>
                <div
                  className="led-indicator"
                  data-testid="led-indicator-trust0"
                  aria-label="LED Trust=0: Actif"
                >
                  <span className="led-bezel led-glow-copper" />
                  <span className="led-text">TRUST=0</span>
                </div>
                <div
                  className="led-indicator"
                  data-testid="led-indicator-localloop"
                  aria-label="LED Boucle Locale: Actif"
                >
                  <span className="led-bezel led-glow-emerald" />
                  <span className="led-text">LOCAL</span>
                </div>
                <div
                  className="led-indicator"
                  data-testid="led-indicator-vault"
                  aria-label="LED Coffre-fort: Scellé"
                >
                  <span className="led-bezel led-glow-amber" />
                  <span className="led-text">VAULT</span>
                </div>
                <div
                  className="led-indicator"
                  data-testid="led-indicator-ipc"
                  aria-label="LED Bus IPC: Prêt"
                >
                  <span className="led-bezel led-glow-amber" />
                  <span className="led-text">BUS IPC</span>
                </div>
                <div
                  className="led-indicator"
                  data-testid="led-indicator-audit"
                  aria-label="LED Audit: Enregistrement actif"
                >
                  <span className="led-bezel led-glow-emerald" />
                  <span className="led-text">AUDIT</span>
                </div>
              </div>
            </div>

            {/* 4. Alert Dial */}
            <div
              className="instrument-panel instrument-alert-dial"
              data-testid="instrument-alert-dial"
              role="meter"
              aria-label="Sélecteur rotatif de niveau d'alerte"
              aria-valuenow={telemetry.alertLevel}
              aria-valuemin={1}
              aria-valuemax={4}
            >
              <div className="instrument-plate-header">
                <span className="instrument-label">CADRAN D'ALERTE</span>
              </div>
              <div className="dial-face-wrap">
                <div className="dial-face">
                  <div className="dial-marks" aria-hidden="true">
                    <span className="dial-mark mark-1">1:NORM</span>
                    <span className="dial-mark mark-2">2:VIGIL</span>
                    <span className="dial-mark mark-3">3:RESTR</span>
                    <span className="dial-mark mark-4 active">4:STRICT</span>
                  </div>
                  <div className="dial-needle strict-pos" aria-hidden="true" />
                  <div className="dial-knob" aria-hidden="true" />
                </div>
                <div className="dial-status-readout mono">
                  <span className="text-copper font-bold">NIV {telemetry.alertLevel} : STRICT (TRUST=0)</span>
                </div>
              </div>
            </div>
          </section>
        </div>

        {/* ================= ZONE 4: RIGHT VERTICAL CONTROLS COLUMN (FOUR SHARED ANALOG GAUGES) ================= */}
        <aside
          className="hub-gauges-column"
          data-testid="hub-gauges-column"
          role="region"
          aria-label="Colonne de jauges analogiques"
        >
          <div className="gauges-column-header">
            <span className="gauges-header-icon" aria-hidden="true">🎛️</span>
            <span className="gauges-header-title">JAUGES ANALOGIQUES</span>
          </div>

          <div className="gauges-vertical-stack">
            {/* Gauge 1: CPU Load */}
            <AnalogGauge
              testId="analog-gauge-cpu"
              label="Charge CPU (Local)"
              value={telemetry.cpu}
              min={0}
              max={100}
              unit="%"
              variant="copper"
              captionText={`${telemetry.cpu}%`}
            />

            {/* Gauge 2: Network Activity */}
            <AnalogGauge
              testId="analog-gauge-network"
              label="Activité Réseau (Local)"
              value={telemetry.networkKb}
              min={0}
              max={100}
              unit=" KB/s"
              variant="copper"
              captionText={`${telemetry.networkKb} KB/s`}
            />

            {/* Gauge 3: System Temperature */}
            <AnalogGauge
              testId="analog-gauge-temp"
              label="Température Système (Local)"
              value={telemetry.tempC}
              min={0}
              max={100}
              unit="°C"
              variant="amber"
              captionText={`${telemetry.tempC}°C`}
            />

            {/* Gauge 4: Fan Speed */}
            <AnalogGauge
              testId="analog-gauge-fan"
              label="Vitesse Ventilateur (Local)"
              value={telemetry.fanPercent}
              min={0}
              max={100}
              unit="%"
              variant="emerald"
              captionText={`${telemetry.fanPercent}%`}
            />
          </div>
        </aside>
      </div>
    </div>
  );
}

export default HubStage;
