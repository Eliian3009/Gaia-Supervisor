import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';
import { NetworkSnapshot, NetworkHealthDiagnostic, NetworkConnectionCapabilities } from '../types';

describe('Reseau and Connexion Operations Routes', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('renders navigation buttons in left rail and navigates to Reseau and Connexion stages', async () => {
    render(<App />);

    // Hub is default stage. Switch to Chat first to see contextual left navigation rail
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));
    await waitFor(() => expect(screen.getByTestId('chat-stage')).toBeInTheDocument());

    // Navigation rail has Reseau and Connexion buttons
    const reseauNavBtn = screen.getByTestId('nav-btn-reseau');
    const connexionNavBtn = screen.getByTestId('nav-btn-connexion');
    expect(reseauNavBtn).toBeInTheDocument();
    expect(connexionNavBtn).toBeInTheDocument();

    // Navigate to Reseau
    fireEvent.click(reseauNavBtn);
    await waitFor(() => {
      expect(screen.getByTestId('reseau-stage')).toBeInTheDocument();
      expect(screen.getByTestId('reseau-stage-frame')).toBeInTheDocument();
      expect(screen.getByTestId('reseau-stage-cockpit')).toBeInTheDocument();
    });

    // Navigate to Connexion
    fireEvent.click(connexionNavBtn);
    await waitFor(() => {
      expect(screen.getByTestId('connexion-stage')).toBeInTheDocument();
      expect(screen.getByTestId('connexion-stage-frame')).toBeInTheDocument();
      expect(screen.getByTestId('connexion-stage-cockpit')).toBeInTheDocument();
    });
  });

  it('supports universal command bar navigation (/reseau, /réseau, /connexion, /connection)', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');

    // /reseau command
    fireEvent.change(cmdInput, { target: { value: '/reseau' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('reseau-stage')).toBeInTheDocument());

    // /réseau with accent
    fireEvent.change(cmdInput, { target: { value: '/réseau' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('reseau-stage')).toBeInTheDocument());

    // /connexion command
    fireEvent.change(cmdInput, { target: { value: '/connexion' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('connexion-stage')).toBeInTheDocument());

    // /connection alias
    fireEvent.change(cmdInput, { target: { value: '/connection' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('connexion-stage')).toBeInTheDocument());
  });

  it('renders Reseau stage with truthful source, timestamp, interfaces, connectivity, and telemetry', async () => {
    render(<App />);

    // Navigate to Reseau via command
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/reseau' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('reseau-stage')).toBeInTheDocument());

    // Check Source and Timestamp displayed in CRT / header
    const crt = screen.getByTestId('reseau-stage-crt-panel');
    expect(crt).toBeInTheDocument();
    expect(screen.getByTestId('reseau-source-label')).toHaveTextContent(/rust-sysinfo-network/i);
    expect(screen.getByTestId('reseau-collected-at-label')).toBeInTheDocument();

    // Check Subsystem sections
    expect(screen.getByTestId('reseau-interfaces-section')).toBeInTheDocument();
    expect(screen.getByTestId('reseau-connectivity-section')).toBeInTheDocument();
    expect(screen.getByTestId('reseau-traffic-section')).toBeInTheDocument();

    // Check Instrument Strip and Gauges
    expect(screen.getByTestId('reseau-stage-instrument-strip')).toBeInTheDocument();
    expect(screen.getByTestId('reseau-stage-gauge')).toBeInTheDocument();
  });

  it('renders explicit UNAVAILABLE state in Reseau stage for missing or unsupported fields', async () => {
    const partialSnapshot: NetworkSnapshot = {
      source: 'test-partial-network-collector',
      collected_at: '2026-08-21T18:00:00Z',
      is_simulated: false,
      interfaces: [],
      connectivity: {
        status: 'unknown',
        default_gateway: null,
        dns_servers: [],
        hostname: null,
        ipv4_available: false,
        ipv6_available: false,
      },
      wifi: {
        is_available: false,
        state: 'not_supported',
        adapter_name: null,
        ssid: null,
        signal_strength_percent: null,
        security_type: null,
        is_hardware_enabled: null,
        unavailable_reason: 'Non supporté sur cet environnement',
      },
      bluetooth: {
        is_available: false,
        state: 'not_supported',
        adapter_name: null,
        is_powered: null,
        paired_devices_count: null,
        unavailable_reason: 'Non supporté sur cet environnement',
      },
    };

    backend.setMockNetworkSnapshot(partialSnapshot);

    render(<App />);
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/reseau' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('reseau-stage')).toBeInTheDocument());

    // Expect explicit "NON DISPONIBLE" or "AUCUNE INTERFACE" text rather than fabricated data
    expect(screen.getByTestId('reseau-interfaces-empty')).toHaveTextContent(/aucune interface/i);
    expect(screen.getByTestId('reseau-gateway-value')).toHaveTextContent(/non disponible|indisponible/i);
    expect(screen.getByTestId('reseau-dns-value')).toHaveTextContent(/non disponible|aucun serveur/i);
  });

  it('renders Connexion stage with Wi-Fi and Bluetooth status, unavailable reasons, and read-only diagnostics', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/connexion' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('connexion-stage')).toBeInTheDocument());

    // Wi-Fi and Bluetooth sections
    expect(screen.getByTestId('connexion-wifi-section')).toBeInTheDocument();
    expect(screen.getByTestId('connexion-bluetooth-section')).toBeInTheDocument();
    expect(screen.getByTestId('connexion-diagnostic-section')).toBeInTheDocument();

    // Check Diagnostic run button
    const runBtn = screen.getByTestId('connexion-run-diagnostic-btn');
    expect(runBtn).toBeInTheDocument();
    fireEvent.click(runBtn);

    await waitFor(() => {
      expect(screen.getByTestId('connexion-diagnostic-status')).toBeInTheDocument();
    });
  });

  it('renders explicit UNAVAILABLE reason when Wi-Fi or Bluetooth is not supported without simulating connections', async () => {
    const mockDiag: NetworkHealthDiagnostic = {
      source: 'test-network-evaluator',
      evaluated_at: '2026-08-21T18:30:00Z',
      status: 'degraded',
      issues: [
        {
          subsystem: 'wifi',
          severity: 'degraded',
          message: 'Adaptateur Wi-Fi non disponible',
          metric_value: null,
          threshold: null,
        },
      ],
      remediation_guidance: [
        {
          subsystem: 'wifi',
          suggestion: 'Vérifier la présence matérielle d\'une carte Wi-Fi.',
          is_safe_read_only: true,
        },
      ],
      snapshot: {
        source: 'test-collector',
        collected_at: '2026-08-21T18:30:00Z',
        is_simulated: false,
        interfaces: [],
        connectivity: {
          status: 'offline',
          default_gateway: null,
          dns_servers: [],
          hostname: 'gaia-offline',
          ipv4_available: false,
          ipv6_available: false,
        },
        wifi: {
          is_available: false,
          state: 'unavailable',
          adapter_name: null,
          ssid: null,
          signal_strength_percent: null,
          security_type: null,
          is_hardware_enabled: false,
          unavailable_reason: 'Adaptateur désactivé ou absent',
        },
        bluetooth: {
          is_available: false,
          state: 'not_supported',
          adapter_name: null,
          is_powered: null,
          paired_devices_count: null,
          unavailable_reason: 'Pilote Bluetooth non chargé',
        },
      },
    };

    backend.setMockNetworkDiagnostic(mockDiag);

    render(<App />);
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/connexion' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('connexion-stage')).toBeInTheDocument());

    expect(screen.getByTestId('connexion-wifi-reason')).toHaveTextContent(/Adaptateur désactivé ou absent/i);
    expect(screen.getByTestId('connexion-bluetooth-reason')).toHaveTextContent(/Pilote Bluetooth non chargé/i);
  });

  it('guarantees no plaintext credential, proxy, or firewall controls', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/connexion' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('connexion-stage')).toBeInTheDocument());

    expect(screen.queryByTestId('input-wifi-password')).not.toBeInTheDocument();
    expect(screen.queryByTestId('input-proxy')).not.toBeInTheDocument();
    expect(screen.queryByTestId('btn-firewall-rule')).not.toBeInTheDocument();

    expect(screen.getByTestId('connexion-read-only-badge')).toHaveTextContent(/trust=0|lecture seule|preview\/confirm/i);
    expect(screen.getByTestId('connexion-trust0-no-actions')).toBeInTheDocument();
  });

  it('exposes Trust=0 preview/confirm controls only when platform capabilities support actions', async () => {
    const supportedCaps: NetworkConnectionCapabilities = {
      platform: 'mock-network-adapter',
      support_level: 'full',
      wifi_connect: true,
      wifi_disconnect: true,
      ethernet_connect: false,
      ethernet_disconnect: false,
      bluetooth_pair: false,
      bluetooth_unpair: false,
      bluetooth_connect: false,
      bluetooth_disconnect: false,
      unavailable_reason: null,
    };

    backend.setMockNetworkConnectionCapabilities(supportedCaps);
    backend.setMockNetworkSnapshot({
      source: 'mock-supported-network',
      collected_at: '2026-08-22T01:00:00Z',
      is_simulated: true,
      interfaces: [],
      connectivity: {
        status: 'online',
        default_gateway: null,
        dns_servers: [],
        hostname: 'gaia-test',
        ipv4_available: true,
        ipv6_available: false,
      },
      wifi: {
        is_available: true,
        state: 'available',
        adapter_name: 'wlan0',
        ssid: 'Gaia-Test-Net',
        signal_strength_percent: 72,
        security_type: 'WPA2',
        is_hardware_enabled: true,
        unavailable_reason: null,
      },
      bluetooth: {
        is_available: false,
        state: 'unavailable',
        adapter_name: null,
        is_powered: null,
        paired_devices_count: null,
        unavailable_reason: 'Non disponible en test',
      },
    });

    render(<App />);
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/connexion' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('connexion-stage')).toBeInTheDocument());

    fireEvent.click(screen.getByText(/TRUST=0 MUTATIONS/i));

    await waitFor(() => {
      expect(screen.getByTestId('connexion-trust0-section')).toBeInTheDocument();
    });

    expect(screen.getByTestId('connexion-preview-wifi-connect')).toBeInTheDocument();
    expect(screen.getByTestId('connexion-preview-wifi-disconnect')).toBeInTheDocument();
    expect(screen.queryByTestId('connexion-preview-bt-pair')).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('connexion-preview-wifi-disconnect'));

    await waitFor(() => {
      expect(screen.getByTestId('connexion-trust0-preview')).toBeInTheDocument();
      expect(screen.getByTestId('btn-confirm-network-action')).toBeInTheDocument();
      expect(screen.getByTestId('btn-deny-network-action')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId('btn-confirm-network-action'));

    await waitFor(() => {
      expect(screen.getByTestId('connexion-trust0-result')).toHaveTextContent(/succès|success|exécutée/i);
    });
  });
});
