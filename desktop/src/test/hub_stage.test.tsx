import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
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

  it('renders target industrial hierarchy with all 4 primary landmark regions', () => {
    render(<HubStage {...defaultProps} />);

    // 1. Primary container is the industrial console hub
    expect(screen.getByTestId('hub-stage')).toHaveAttribute('aria-label', expect.stringMatching(/GAIA-OS/i));

    // 2. Fixed left vertical GAIA-OS navigation landmark
    const leftNav = screen.getByRole('navigation', { name: /GAIA-OS/i });
    expect(leftNav).toBeInTheDocument();
    expect(screen.getByTestId('hub-gaia-nav')).toBeInTheDocument();

    // 3. Dominant large central CRT 'TABLEAU DE BORD' landmark
    const centralCrt = screen.getByRole('region', { name: /TABLEAU DE BORD/i });
    expect(centralCrt).toBeInTheDocument();
    expect(screen.getByTestId('hub-central-crt')).toBeInTheDocument();

    // 4. Lower central instrument strip landmark
    const instrumentStrip = screen.getByRole('region', { name: /instrument/i });
    expect(instrumentStrip).toBeInTheDocument();
    expect(screen.getByTestId('hub-instrument-strip')).toBeInTheDocument();

    // 5. Right vertical controls column landmark with analog gauges
    const gaugesColumn = screen.getByRole('region', { name: /jauges|gauges/i });
    expect(gaugesColumn).toBeInTheDocument();
    expect(screen.getByTestId('hub-gauges-column')).toBeInTheDocument();
  });

  it('renders fixed left GAIA-OS navigation with exactly 10 icon/text control rows', () => {
    render(<HubStage {...defaultProps} />);

    const nav = screen.getByTestId('hub-gaia-nav');
    const controlRows = nav.querySelectorAll('.hub-nav-row');
    expect(controlRows.length).toBe(10);

    // Verify key control rows exist with accessible text inside nav
    expect(screen.getByTestId('hub-nav-row-hub')).toHaveTextContent(/VUE SYSTÈME/i);
    expect(screen.getByTestId('hub-nav-row-chat')).toHaveTextContent(/DIALOGUE IA/i);
    expect(screen.getByTestId('hub-nav-row-telemetry')).toHaveTextContent(/TÉLÉMÉTRIE/i);
    expect(screen.getByTestId('hub-nav-row-trust0')).toHaveTextContent(/SÉCURITÉ TRUST=0/i);
    expect(screen.getByTestId('hub-nav-row-network')).toHaveTextContent(/RÉSEAU & MESH/i);
    expect(screen.getByTestId('hub-nav-row-vault')).toHaveTextContent(/COFFRE & VAULT/i);
    expect(screen.getByTestId('hub-nav-row-tools')).toHaveTextContent(/REGISTRE OUTILS/i);
    expect(screen.getByTestId('hub-nav-row-audit')).toHaveTextContent(/JOURNAL D'AUDIT/i);
    expect(screen.getByTestId('hub-nav-row-terminal')).toHaveTextContent(/TERMINAL NOYAU/i);
    expect(screen.getByTestId('hub-nav-row-config')).toHaveTextContent(/CONFIGURATION/i);
  });

  it('triggers module selection and chat creation from navigation rows and quick triggers', () => {
    const onSelectModule = vi.fn();
    const onNewChat = vi.fn();

    render(
      <HubStage
        {...defaultProps}
        onSelectModule={onSelectModule}
        onNewChat={onNewChat}
      />
    );

    // Click chat row in nav
    const chatNavBtn = screen.getByTestId('hub-nav-row-chat');
    fireEvent.click(chatNavBtn);
    expect(onSelectModule).toHaveBeenCalledWith('chat');

    // Click quick chat trigger button
    const newChatBtn = screen.getByTestId('hub-quick-new-chat-btn');
    fireEvent.click(newChatBtn);
    expect(onNewChat).toHaveBeenCalled();
  });

  it('renders dominant central CRT TABLEAU DE BORD with telemetry text, telemetry graph and accessible equivalents', () => {
    render(<HubStage {...defaultProps} />);

    const centralCrt = screen.getByTestId('hub-central-crt');
    expect(centralCrt).toHaveTextContent(/TABLEAU DE BORD/i);
    expect(centralCrt).toHaveTextContent(/GAIA-OS RUST/i);
    expect(centralCrt).toHaveTextContent(/TRUST=0/i);
    expect(centralCrt).toHaveTextContent(/SQLITE WAL/i);

    // Real-time telemetry graph with accessible description
    const telemetryGraph = screen.getByTestId('crt-telemetry-graph');
    expect(telemetryGraph).toBeInTheDocument();
    expect(telemetryGraph.getAttribute('aria-label')).toMatch(/telemetry|télémétrie/i);
  });

  it('renders lower instrument strip with clock, signal CRT, LED states, and alert dial', () => {
    render(<HubStage {...defaultProps} />);

    // Clock instrument
    const clock = screen.getByTestId('instrument-clock');
    expect(clock).toBeInTheDocument();
    expect(clock).toHaveAttribute('aria-label', expect.stringMatching(/horloge|clock|temps/i));

    // Signal CRT monitor
    const signalCrt = screen.getByTestId('instrument-signal-crt');
    expect(signalCrt).toBeInTheDocument();
    expect(signalCrt).toHaveAttribute('aria-label', expect.stringMatching(/signal/i));

    // LED status bank
    const ledBank = screen.getByTestId('instrument-led-states');
    expect(ledBank).toBeInTheDocument();
    expect(ledBank).toHaveAttribute('role', 'group');
    expect(screen.getByTestId('led-indicator-power')).toBeInTheDocument();
    expect(screen.getByTestId('led-indicator-trust0')).toBeInTheDocument();

    // Alert Dial
    const alertDial = screen.getByTestId('instrument-alert-dial');
    expect(alertDial).toBeInTheDocument();
    expect(alertDial).toHaveAttribute('role', 'meter');
    expect(alertDial).toHaveAttribute('aria-label', expect.stringMatching(/alerte|alert/i));
  });

  it('renders right column with four analog gauges with accessible text equivalents (CPU, Network, Temp, Fan)', () => {
    render(<HubStage {...defaultProps} />);

    const gaugesColumn = screen.getByTestId('hub-gauges-column');
    expect(gaugesColumn).toBeInTheDocument();

    // Four distinct analog gauges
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
