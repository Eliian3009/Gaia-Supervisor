import { useState, useEffect } from 'react';
import { ModuleMetadata, ProviderStatus } from '../../types';
import { CRTScreenWidget } from '../../components/copper-console/CRTScreenWidget';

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
}

export function HubStage({
  modules,
  providers,
  onSelectModule,
  onNewChat,
}: HubStageProps) {
  const [activeRowId, setActiveRowId] = useState<string>('hub');
  const [clockTime, setClockTime] = useState<string>('00:00:00 UTC');

  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      const isoTime = now.toTimeString().split(' ')[0] + ' UTC';
      setClockTime(isoTime);
    };
    updateTime();
    const interval = setInterval(updateTime, 1000);
    return () => clearInterval(interval);
  }, []);

  // Compute active local provider summary
  const localProvider = providers.find((p) => !p.requires_confirmation) || { name: 'Ollama Local', enabled: true };

  // Fixed 10 Control Rows according to Gaia-OS Industrial Target
  const controlRows: ControlRow[] = [
    {
      id: 'hub',
      index: '01',
      icon: '⬡',
      label: 'VUE SYSTÈME',
      status: 'ACTIF',
      targetModule: 'hub',
    },
    {
      id: 'chat',
      index: '02',
      icon: '💬',
      label: 'DIALOGUE IA',
      status: 'PRÊT',
      targetModule: 'chat',
    },
    {
      id: 'telemetry',
      index: '03',
      icon: '⚡',
      label: 'TÉLÉMÉTRIE',
      status: 'STREAM',
      targetModule: 'hub',
    },
    {
      id: 'trust0',
      index: '04',
      icon: '🛡️',
      label: 'SÉCURITÉ TRUST=0',
      status: 'STRICT',
      targetModule: 'hub',
    },
    {
      id: 'network',
      index: '05',
      icon: '🌐',
      label: 'RÉSEAU & MESH',
      status: 'LOCAL',
      targetModule: 'hub',
    },
    {
      id: 'vault',
      index: '06',
      icon: '🔒',
      label: 'COFFRE & VAULT',
      status: 'SCELLÉ',
      targetModule: 'hub',
    },
    {
      id: 'tools',
      index: '07',
      icon: '⚙️',
      label: 'REGISTRE OUTILS',
      status: '461 DISPO',
      targetModule: 'hub',
    },
    {
      id: 'audit',
      index: '08',
      icon: '📋',
      label: "JOURNAL D'AUDIT",
      status: 'SYNCHRO',
      targetModule: 'hub',
    },
    {
      id: 'terminal',
      index: '09',
      icon: '🖥️',
      label: 'TERMINAL NOYAU',
      status: 'ISOLÉ',
      targetModule: 'hub',
    },
    {
      id: 'config',
      index: '10',
      icon: '🔧',
      label: 'CONFIGURATION',
      status: 'STABLE',
      targetModule: 'hub',
    },
  ];

  const handleRowClick = (row: ControlRow) => {
    setActiveRowId(row.id);
    if (row.id === 'chat') {
      onSelectModule('chat');
    } else if (row.targetModule) {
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
          <span className="serial-status">ÉTAT : 100% OFFLINE</span>
        </div>
      </div>

      {/* Main Console Cockpit Layout */}
      <div className="industrial-cockpit-grid">
        {/* ================= ZONE 1: FIXED LEFT VERTICAL GAIA-OS NAVIGATION (10 ROWS) ================= */}
        <nav
          className="hub-left-nav"
          data-testid="hub-gaia-nav"
          aria-label="Navigation GAIA-OS"
        >
          <div className="hub-nav-plate-header">
            <span className="nav-plate-led" aria-hidden="true" />
            <span className="nav-plate-title">CONTRÔLES SYSTÈME</span>
          </div>

          <div className="hub-nav-rows-container">
            {controlRows.map((row) => (
              <button
                key={row.id}
                type="button"
                className={`hub-nav-row ${activeRowId === row.id ? 'active' : ''}`}
                data-testid={`hub-nav-row-${row.id}`}
                onClick={() => handleRowClick(row)}
                aria-label={`${row.index} ${row.label} - Statut ${row.status}`}
              >
                <div className="nav-row-left">
                  <span className="nav-row-index">{row.index}</span>
                  <span className="nav-row-icon" aria-hidden="true">
                    {row.icon}
                  </span>
                  <span className="nav-row-label">{row.label}</span>
                </div>
                <span className="nav-row-status">{row.status}</span>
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
        </nav>

        {/* ================= CENTER COLUMN: DOMINANT CRT + LOWER INSTRUMENT STRIP ================= */}
        <div className="hub-center-cockpit">
          {/* ZONE 2: DOMINANT LARGE CENTRAL CRT 'TABLEAU DE BORD' */}
          <div
            className="hub-central-crt-section"
            data-testid="hub-central-crt"
          >
            <CRTScreenWidget title="TABLEAU DE BORD" status="OPÉRATIONNEL · 0 ERREUR" variant="copper">
              <div className="tableau-de-bord-content">
                {/* System Telemetry Header Line */}
                <div className="crt-telemetry-header">
                  <div className="crt-header-cell">
                    <span className="crt-dim">KERNEL:</span> <strong>GAIA-OS RUST V0.1.0</strong>
                  </div>
                  <div className="crt-header-cell">
                    <span className="crt-dim">POLITIQUE:</span> <strong className="text-copper">TRUST=0 ENFORCED</strong>
                  </div>
                  <div className="crt-header-cell">
                    <span className="crt-dim">PERSISTANCE:</span> <strong>SQLITE WAL (ISOLÉ)</strong>
                  </div>
                </div>

                {/* Real-time CRT Telemetry Vector / ASCII Graph */}
                <div
                  className="crt-telemetry-graph-wrap"
                  data-testid="crt-telemetry-graph"
                  role="img"
                  aria-label="Graphique telemetry en temps réel de stabilité système"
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
                        d="M0,55 Q40,30 80,45 T160,25 T240,40 T320,15 T400,35 T480,20 L500,28 L500,80 L0,80 Z"
                        fill="url(#crtCopperGradient)"
                      />
                      <path
                        d="M0,55 Q40,30 80,45 T160,25 T240,40 T320,15 T400,35 T480,20 L500,28"
                        fill="none"
                        stroke="#f28b4b"
                        strokeWidth="2"
                      />
                    </svg>
                  </div>

                  <div className="crt-graph-readouts">
                    <div className="graph-stat">
                      <span className="stat-label">FRÉQUENCE PORTEUSE</span>
                      <span className="stat-value">433.92 MHz</span>
                    </div>
                    <div className="graph-stat">
                      <span className="stat-label">STABILITÉ BOUCLE</span>
                      <span className="stat-value text-copper">99.88%</span>
                    </div>
                    <div className="graph-stat">
                      <span className="stat-label">LATENCE IPC</span>
                      <span className="stat-value">0.12 ms</span>
                    </div>
                    <div className="graph-stat">
                      <span className="stat-label">AUDIT HASH</span>
                      <span className="stat-value">SHA-256 VALIDÉ</span>
                    </div>
                  </div>

                  <span className="sr-only">
                    Graphique télémétrique montrant la stabilité du système à 99.88% et une latence IPC de 0.12ms sous noyau Rust.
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
                      <span className="matrix-key">STORAGE INTERNE :</span>
                      <span className="matrix-val">SQLITE WAL (CHATS + AUDIT)</span>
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
                      <span className="matrix-key">CANAL DÉDIÉ :</span>
                      <span className="matrix-val">TAURI V2 IPC MUTEX ISOLÉ</span>
                    </div>
                  </div>
                </div>

                {/* Registered Modules Industrial Status Bar */}
                <div className="crt-modules-strip">
                  <span className="strip-title">MODULES DÉCLARÉS :</span>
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

          {/* ZONE 3: LOWER CENTRAL INSTRUMENT STRIP */}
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
                <span className="clock-sub">FONCTIONNEMENT : CONTINU · SYNCHRO RUST</span>
              </div>
            </div>

            {/* 2. Signal CRT Oscilloscope */}
            <div
              className="instrument-panel instrument-signal"
              data-testid="instrument-signal-crt"
              role="region"
              aria-label="Moniteur signal CRT de liaison"
            >
              <div className="instrument-plate-header">
                <span className="instrument-label">SIGNAL RX / TX</span>
                <span className="signal-badge">VERROUILLÉ</span>
              </div>
              <div className="signal-crt-glass">
                <div className="signal-raster-wave" aria-hidden="true" />
                <div className="signal-readout mono">
                  <span>CANAL : LOCALHOST // 127.0.0.1</span>
                  <span>PORTEUSE : 433.92 MHz · 0 dBm</span>
                </div>
              </div>
            </div>

            {/* 3. LED States Bank */}
            <div
              className="instrument-panel instrument-leds"
              data-testid="instrument-led-states"
              role="group"
              aria-label="Indicateurs d'état LED"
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
              aria-valuenow={4}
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
                  <span className="text-copper font-bold">NIV 4 : STRICT (TRUST=0)</span>
                </div>
              </div>
            </div>
          </section>
        </div>

        {/* ================= ZONE 4: RIGHT VERTICAL CONTROLS COLUMN (FOUR ANALOG GAUGES) ================= */}
        <aside
          className="hub-gauges-column"
          data-testid="hub-gauges-column"
          role="region"
          aria-label="Colonne de jauges analogiques"
        >
          <div className="gauges-column-header">
            <span className="gauges-header-icon">🎛️</span>
            <span className="gauges-header-title">JAUGES ANALOGIQUES</span>
          </div>

          <div className="gauges-vertical-stack">
            {/* Gauge 1: CPU Load */}
            <div
              className="analog-gauge-unit"
              data-testid="analog-gauge-cpu"
              role="meter"
              aria-label="Charge CPU"
              aria-valuenow={28}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div className="gauge-frame">
                <div className="gauge-dial-arc">
                  <div className="gauge-needle needle-cpu" aria-hidden="true" />
                  <div className="gauge-pivot" aria-hidden="true" />
                </div>
              </div>
              <div className="gauge-caption mono">
                <span className="gauge-name">CHARGE CPU</span>
                <span className="gauge-numeric text-copper">28%</span>
              </div>
            </div>

            {/* Gauge 2: Network Activity */}
            <div
              className="analog-gauge-unit"
              data-testid="analog-gauge-network"
              role="meter"
              aria-label="Activité Réseau"
              aria-valuenow={14}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div className="gauge-frame">
                <div className="gauge-dial-arc">
                  <div className="gauge-needle needle-net" aria-hidden="true" />
                  <div className="gauge-pivot" aria-hidden="true" />
                </div>
              </div>
              <div className="gauge-caption mono">
                <span className="gauge-name">ACTIVITÉ RÉSEAU</span>
                <span className="gauge-numeric text-copper">14 KB/s</span>
              </div>
            </div>

            {/* Gauge 3: System Temperature */}
            <div
              className="analog-gauge-unit"
              data-testid="analog-gauge-temp"
              role="meter"
              aria-label="Température Système"
              aria-valuenow={42}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div className="gauge-frame">
                <div className="gauge-dial-arc">
                  <div className="gauge-needle needle-temp" aria-hidden="true" />
                  <div className="gauge-pivot" aria-hidden="true" />
                </div>
              </div>
              <div className="gauge-caption mono">
                <span className="gauge-name">TEMPÉRATURE</span>
                <span className="gauge-numeric text-amber">42°C</span>
              </div>
            </div>

            {/* Gauge 4: Fan Speed */}
            <div
              className="analog-gauge-unit"
              data-testid="analog-gauge-fan"
              role="meter"
              aria-label="Vitesse Ventilateur"
              aria-valuenow={65}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div className="gauge-frame">
                <div className="gauge-dial-arc">
                  <div className="gauge-needle needle-fan" aria-hidden="true" />
                  <div className="gauge-pivot" aria-hidden="true" />
                </div>
              </div>
              <div className="gauge-caption mono">
                <span className="gauge-name">VENTILATEUR</span>
                <span className="gauge-numeric text-emerald">65%</span>
              </div>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}

export default HubStage;
