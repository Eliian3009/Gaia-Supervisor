import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import { HubStage } from '../features/hub/HubStage';
import { ModuleMetadata, ProviderStatus } from '../types';

describe('Gaia-OS Industrial Copper Console HubStage Target Specification', () => {
  const mockModules: ModuleMetadata[] = [
    {
      id: 'chat',
      name: 'Chat Rust',
      version: '0.1.0',
      description: 'Module de conversation sécurisé Trust=0',
      enabled: true,
    },
    {
      id: 'hub',
      name: 'Hub Système',
      version: '0.1.0',
      description: 'Poste de commande centralisé',
      enabled: true,
    },
    {
      id: 'notes',
      name: 'Notes',
      version: '0.1.0',
      description: 'Bloc-notes chiffré',
      enabled: true,
    },
    {
      id: 'contacts',
      name: 'Contacts',
      version: '0.1.0',
      description: 'Annuaire local',
      enabled: true,
    },
    {
      id: 'agenda',
      name: 'Agenda',
      version: '0.1.0',
      description: 'Calendrier local',
      enabled: true,
    },
    {
      id: 'fichiers',
      name: 'Fichiers',
      version: '0.1.0',
      description: 'Gestionnaire de fichiers',
      enabled: true,
    },
    {
      id: 'savoir',
      name: 'Savoir',
      version: '0.1.0',
      description: 'Index de connaissances',
      enabled: true,
    },
  ];

  const mockProviders: ProviderStatus[] = [
    {
      id: 'ollama',
      name: 'Ollama Local',
      enabled: true,
      has_key: true,
      requires_confirmation: false,
    },
  ];

  const defaultProps = {
    modules: mockModules,
    providers: mockProviders,
    onSelectModule: vi.fn(),
    onNewChat: vi.fn(),
  };

  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('renders target industrial hierarchy with all 4 primary landmark regions', () => {
    render(<HubStage {...defaultProps} />);

    // 1. Primary container is the industrial console hub
    expect(screen.getByTestId('hub-stage')).toHaveAttribute('aria-label', expect.stringMatching(/GAIA-OS|Poste de Commande/i));

    // 2. Fixed left vertical GAIA-OS control rail landmark
    const leftNav = screen.getByRole('navigation', { name: /GAIA-OS|Contrôles/i });
    expect(leftNav).toBeInTheDocument();
    expect(screen.getByTestId('hub-gaia-nav')).toBeInTheDocument();

    // 3. Dominant large central CRT 'TABLEAU DE BORD' landmark
    const centralCrt = screen.getByRole('region', { name: /TABLEAU DE BORD/i });
    expect(centralCrt).toBeInTheDocument();
    expect(screen.getByTestId('hub-central-crt')).toBeInTheDocument();

    // 4. Lower central instrument strip landmark with 4 distinct panels
    const instrumentStrip = screen.getByRole('region', { name: /instrument/i });
    expect(instrumentStrip).toBeInTheDocument();
    expect(screen.getByTestId('hub-instrument-strip')).toBeInTheDocument();

    // 5. Right vertical controls column landmark with four analog gauges
    const gaugesColumn = screen.getByRole('region', { name: /jauges|gauges/i });
    expect(gaugesColumn).toBeInTheDocument();
    expect(screen.getByTestId('hub-gauges-column')).toBeInTheDocument();
  });

  it('renders fixed left GAIA-OS navigation with exactly 10 numbered module access rows', () => {
    render(<HubStage {...defaultProps} />);

    const nav = screen.getByTestId('hub-gaia-nav');
    const controlRows = nav.querySelectorAll('.hub-nav-row');
    expect(controlRows.length).toBe(10);

    // 7 Real Existing Routes:
    // 01: HUB (Vue Système / Poste Central)
    // 02: CHAT (Dialogue IA)
    // 03: NOTES (Bloc-notes)
    // 04: CONTACTS (Annuaire)
    // 05: AGENDA (Calendrier)
    // 06: FICHIERS (Explorateur Local)
    // 07: SAVOIR (Base de Connaissances)
    expect(screen.getByTestId('hub-nav-row-hub')).toHaveTextContent(/01/);
    expect(screen.getByTestId('hub-nav-row-hub')).toHaveTextContent(/HUB|VUE SYSTÈME/i);

    expect(screen.getByTestId('hub-nav-row-chat')).toHaveTextContent(/02/);
    expect(screen.getByTestId('hub-nav-row-chat')).toHaveTextContent(/CHAT|DIALOGUE/i);

    expect(screen.getByTestId('hub-nav-row-notes')).toHaveTextContent(/03/);
    expect(screen.getByTestId('hub-nav-row-notes')).toHaveTextContent(/NOTES/i);

    expect(screen.getByTestId('hub-nav-row-contacts')).toHaveTextContent(/04/);
    expect(screen.getByTestId('hub-nav-row-contacts')).toHaveTextContent(/CONTACTS/i);

    expect(screen.getByTestId('hub-nav-row-agenda')).toHaveTextContent(/05/);
    expect(screen.getByTestId('hub-nav-row-agenda')).toHaveTextContent(/AGENDA/i);

    expect(screen.getByTestId('hub-nav-row-fichiers')).toHaveTextContent(/06/);
    expect(screen.getByTestId('hub-nav-row-fichiers')).toHaveTextContent(/FICHIERS/i);

    expect(screen.getByTestId('hub-nav-row-savoir')).toHaveTextContent(/07/);
    expect(screen.getByTestId('hub-nav-row-savoir')).toHaveTextContent(/SAVOIR/i);

    // 3 Disabled Clearly-Marked Future Modules:
    // 08: TERMINAL (Terminal Noyau - Bientôt / Prévu / Désactivé)
    // 09: MAILLAGE (Réseau & Mesh - Bientôt / Prévu / Désactivé)
    // 10: CONFIGURATION (Paramètres Avancés - Bientôt / Prévu / Désactivé)
    const rowTerminal = screen.getByTestId('hub-nav-row-terminal');
    expect(rowTerminal).toHaveTextContent(/08/);
    expect(rowTerminal).toHaveTextContent(/TERMINAL/i);
    expect(rowTerminal).toHaveTextContent(/FUTUR|PRÉVU|BIENTÔT|INDISPO/i);
    expect(rowTerminal).toBeDisabled();

    const rowMesh = screen.getByTestId('hub-nav-row-mesh');
    expect(rowMesh).toHaveTextContent(/09/);
    expect(rowMesh).toHaveTextContent(/MAILLAGE|MESH|RÉSEAU/i);
    expect(rowMesh).toHaveTextContent(/FUTUR|PRÉVU|BIENTÔT|INDISPO/i);
    expect(rowMesh).toBeDisabled();

    const rowConfig = screen.getByTestId('hub-nav-row-config');
    expect(rowConfig).toHaveTextContent(/10/);
    expect(rowConfig).toHaveTextContent(/CONFIG/i);
    expect(rowConfig).toHaveTextContent(/FUTUR|PRÉVU|BIENTÔT|INDISPO/i);
    expect(rowConfig).toBeDisabled();
  });

  it('wires real existing routes correctly to onSelectModule and prevents disabled rows from triggering navigation', () => {
    const onSelectModule = vi.fn();
    const onNewChat = vi.fn();

    render(
      <HubStage
        {...defaultProps}
        onSelectModule={onSelectModule}
        onNewChat={onNewChat}
      />
    );

    // Click Hub
    fireEvent.click(screen.getByTestId('hub-nav-row-hub'));
    expect(onSelectModule).toHaveBeenCalledWith('hub');

    // Click Chat
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));
    expect(onSelectModule).toHaveBeenCalledWith('chat');

    // Click Notes
    fireEvent.click(screen.getByTestId('hub-nav-row-notes'));
    expect(onSelectModule).toHaveBeenCalledWith('notes');

    // Click Contacts
    fireEvent.click(screen.getByTestId('hub-nav-row-contacts'));
    expect(onSelectModule).toHaveBeenCalledWith('contacts');

    // Click Agenda
    fireEvent.click(screen.getByTestId('hub-nav-row-agenda'));
    expect(onSelectModule).toHaveBeenCalledWith('agenda');

    // Click Fichiers
    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));
    expect(onSelectModule).toHaveBeenCalledWith('fichiers');

    // Click Savoir
    fireEvent.click(screen.getByTestId('hub-nav-row-savoir'));
    expect(onSelectModule).toHaveBeenCalledWith('savoir');

    // Attempt to click disabled rows - should NOT trigger onSelectModule
    onSelectModule.mockClear();
    fireEvent.click(screen.getByTestId('hub-nav-row-terminal'));
    fireEvent.click(screen.getByTestId('hub-nav-row-mesh'));
    fireEvent.click(screen.getByTestId('hub-nav-row-config'));
    expect(onSelectModule).not.toHaveBeenCalled();

    // Quick chat trigger button
    const newChatBtn = screen.getByTestId('hub-quick-new-chat-btn');
    fireEvent.click(newChatBtn);
    expect(onNewChat).toHaveBeenCalled();
  });

  it('renders dominant central CRT TABLEAU DE BORD with live local telemetry data, SVG/CSS graph, and local/simulated label', () => {
    render(<HubStage {...defaultProps} />);

    const centralCrt = screen.getByTestId('hub-central-crt');
    expect(centralCrt).toHaveTextContent(/TABLEAU DE BORD/i);
    expect(centralCrt).toHaveTextContent(/GAIA-OS RUST/i);
    expect(centralCrt).toHaveTextContent(/TRUST=0/i);
    expect(centralCrt).toHaveTextContent(/SQLITE WAL/i);

    // Must clearly indicate that telemetry is local / simulated
    expect(centralCrt).toHaveTextContent(/LOCAL|SIMULÉ|SIMULATED/i);

    // Real-time telemetry graph with accessible description
    const telemetryGraph = screen.getByTestId('crt-telemetry-graph');
    expect(telemetryGraph).toBeInTheDocument();
    expect(telemetryGraph.getAttribute('aria-label')).toMatch(/telemetry|télémétrie/i);

    // SVG element present inside graph
    const svgEl = telemetryGraph.querySelector('svg');
    expect(svgEl).toBeInTheDocument();
  });

  it('updates live local telemetry data on periodic interval', () => {
    render(<HubStage {...defaultProps} />);

    // Capture initial values of CPU / telemetry readouts
    const cpuGauge = screen.getByTestId('analog-gauge-cpu');
    const initialCpu = cpuGauge.getAttribute('aria-valuenow');
    expect(Number(initialCpu)).toBe(28);

    // Advance timers by 2 seconds
    act(() => {
      vi.advanceTimersByTime(2000);
    });

    const updatedCpu = screen.getByTestId('analog-gauge-cpu').getAttribute('aria-valuenow');
    // Ensure value is defined and valid number
    expect(Number(updatedCpu)).toBeGreaterThanOrEqual(0);
    expect(Number(updatedCpu)).toBeLessThanOrEqual(100);

    // Advance timers again
    act(() => {
      vi.advanceTimersByTime(4000);
    });

    const laterCpu = screen.getByTestId('analog-gauge-cpu').getAttribute('aria-valuenow');
    expect(Number(laterCpu)).toBeGreaterThanOrEqual(0);
    expect(Number(laterCpu)).toBeLessThanOrEqual(100);
  });

  it('renders lower four-part instrument strip: clock, signal graph, service LEDs, alert dial', () => {
    render(<HubStage {...defaultProps} />);

    // 1. Clock instrument
    const clock = screen.getByTestId('instrument-clock');
    expect(clock).toBeInTheDocument();
    expect(clock).toHaveAttribute('aria-label', expect.stringMatching(/horloge|clock|temps/i));

    // 2. Signal graph monitor
    const signalCrt = screen.getByTestId('instrument-signal-crt');
    expect(signalCrt).toBeInTheDocument();
    expect(signalCrt).toHaveAttribute('aria-label', expect.stringMatching(/signal/i));

    // 3. Service LEDs bank
    const ledBank = screen.getByTestId('instrument-led-states');
    expect(ledBank).toBeInTheDocument();
    expect(ledBank).toHaveAttribute('role', 'group');
    expect(screen.getByTestId('led-indicator-power')).toBeInTheDocument();
    expect(screen.getByTestId('led-indicator-trust0')).toBeInTheDocument();

    // 4. Alert Dial
    const alertDial = screen.getByTestId('instrument-alert-dial');
    expect(alertDial).toBeInTheDocument();
    expect(alertDial).toHaveAttribute('role', 'meter');
    expect(alertDial).toHaveAttribute('aria-label', expect.stringMatching(/alerte|alert/i));
  });

  it('renders right four analog gauges: CPU, network, temperature, fan with accessible text', () => {
    render(<HubStage {...defaultProps} />);

    const gaugesColumn = screen.getByTestId('hub-gauges-column');
    expect(gaugesColumn).toBeInTheDocument();

    // Four distinct analog gauges: CPU, Network, Temperature, Fan
    const cpuGauge = screen.getByTestId('analog-gauge-cpu');
    const netGauge = screen.getByTestId('analog-gauge-network');
    const tempGauge = screen.getByTestId('analog-gauge-temp');
    const fanGauge = screen.getByTestId('analog-gauge-fan');

    expect(cpuGauge).toBeInTheDocument();
    expect(netGauge).toBeInTheDocument();
    expect(tempGauge).toBeInTheDocument();
    expect(fanGauge).toBeInTheDocument();

    // All gauges must have role="meter" and accessible labels and values
    expect(cpuGauge).toHaveAttribute('role', 'meter');
    expect(cpuGauge).toHaveAttribute('aria-label', expect.stringMatching(/cpu|charge/i));
    expect(cpuGauge).toHaveAttribute('aria-valuenow');

    expect(netGauge).toHaveAttribute('role', 'meter');
    expect(netGauge).toHaveAttribute('aria-label', expect.stringMatching(/réseau|network/i));
    expect(netGauge).toHaveAttribute('aria-valuenow');

    expect(tempGauge).toHaveAttribute('role', 'meter');
    expect(tempGauge).toHaveAttribute('aria-label', expect.stringMatching(/temp/i));
    expect(tempGauge).toHaveAttribute('aria-valuenow');

    expect(fanGauge).toHaveAttribute('role', 'meter');
    expect(fanGauge).toHaveAttribute('aria-label', expect.stringMatching(/fan|ventilateur/i));
    expect(fanGauge).toHaveAttribute('aria-valuenow');
  });
});
