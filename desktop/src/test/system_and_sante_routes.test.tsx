import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';
import { SystemSnapshot, HealthDiagnostic } from '../types';

describe('System and Santé Operations Routes', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('renders navigation buttons in left rail and navigates to System and Santé stages', async () => {
    render(<App />);

    // Hub is default stage. Switch to Chat first to see contextual left navigation rail
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));
    await waitFor(() => expect(screen.getByTestId('chat-stage')).toBeInTheDocument());

    // Navigation rail has System and Santé buttons
    const systemNavBtn = screen.getByTestId('nav-btn-system');
    const santeNavBtn = screen.getByTestId('nav-btn-sante');
    expect(systemNavBtn).toBeInTheDocument();
    expect(santeNavBtn).toBeInTheDocument();

    // Navigate to System
    fireEvent.click(systemNavBtn);
    await waitFor(() => {
      expect(screen.getByTestId('system-stage')).toBeInTheDocument();
      expect(screen.getByTestId('system-stage-frame')).toBeInTheDocument();
      expect(screen.getByTestId('system-stage-cockpit')).toBeInTheDocument();
    });

    // Navigate to Santé
    fireEvent.click(santeNavBtn);
    await waitFor(() => {
      expect(screen.getByTestId('sante-stage')).toBeInTheDocument();
      expect(screen.getByTestId('sante-stage-frame')).toBeInTheDocument();
      expect(screen.getByTestId('sante-stage-cockpit')).toBeInTheDocument();
    });
  });

  it('supports universal command bar navigation (/system, /sante, /santé)', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');

    // /system command
    fireEvent.change(cmdInput, { target: { value: '/system' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('system-stage')).toBeInTheDocument());

    // /sante command
    fireEvent.change(cmdInput, { target: { value: '/sante' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('sante-stage')).toBeInTheDocument());

    // /santé with accent
    fireEvent.change(cmdInput, { target: { value: '/santé' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('sante-stage')).toBeInTheDocument());
  });

  it('renders System stage with truthful source, timestamp, CPU, memory, disks, OS, and process summary', async () => {
    render(<App />);

    // Navigate to System via command
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/system' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('system-stage')).toBeInTheDocument());

    // Check Source and Timestamp displayed in CRT / header
    const crt = screen.getByTestId('system-stage-crt-panel');
    expect(crt).toBeInTheDocument();
    expect(screen.getByTestId('system-source-label')).toHaveTextContent(/rust-sysinfo/i);
    expect(screen.getByTestId('system-collected-at-label')).toBeInTheDocument();

    // Check Subsystem data elements
    expect(screen.getByTestId('system-cpu-section')).toBeInTheDocument();
    expect(screen.getByTestId('system-memory-section')).toBeInTheDocument();
    expect(screen.getByTestId('system-disks-section')).toBeInTheDocument();
    expect(screen.getByTestId('system-os-section')).toBeInTheDocument();
    expect(screen.getByTestId('system-processes-section')).toBeInTheDocument();

    // Check Instrument Strip and Gauges
    expect(screen.getByTestId('system-stage-instrument-strip')).toBeInTheDocument();
    expect(screen.getByTestId('system-stage-gauge')).toBeInTheDocument();
    expect(screen.getByTestId('system-gauge-memory')).toBeInTheDocument();
  });

  it('renders explicit UNAVAILABLE state for missing or unsupported system fields without guessing', async () => {
    // Inject snapshot with partial/unavailable fields
    const partialSnapshot: SystemSnapshot = {
      source: 'test-partial-collector',
      collected_at: '2026-08-21T18:00:00Z',
      is_simulated: false,
      cpu: {
        usage_percent: null,
        core_count: null,
        brand: null,
        frequency_mhz: null,
      },
      memory: {
        total_mb: null,
        used_mb: null,
        free_mb: null,
        usage_percent: null,
      },
      swap: {
        total_mb: null,
        used_mb: null,
        usage_percent: null,
      },
      os: {
        name: null,
        kernel_version: null,
        os_version: null,
        host_name: null,
        uptime_seconds: null,
      },
      disks: [],
      process_summary: {
        total_processes: null,
        running_processes: null,
        top_cpu_processes: [],
        top_memory_processes: [],
      },
    };

    backend.setMockSystemSnapshot(partialSnapshot);

    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/system' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('system-stage')).toBeInTheDocument());

    // Must show explicit UNAVAILABLE text for missing fields
    const unavailableElements = screen.getAllByText(/NON DISPONIBLE|INDISPONIBLE|UNAVAILABLE/i);
    expect(unavailableElements.length).toBeGreaterThan(0);
    expect(screen.getByTestId('system-source-label')).toHaveTextContent('test-partial-collector');
  });

  it('renders Santé stage with normal state and nominal subsystem guidance', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/sante' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('sante-stage')).toBeInTheDocument());

    // Health Status Badge
    const statusBadge = screen.getByTestId('sante-status-badge');
    expect(statusBadge).toHaveTextContent(/NORMAL|OPÉRATIONNEL/i);

    // Source and Evaluated At
    expect(screen.getByTestId('sante-source-label')).toBeInTheDocument();
    expect(screen.getByTestId('sante-evaluated-at-label')).toBeInTheDocument();

    // Inspector and Instruments
    expect(screen.getByTestId('sante-stage-instrument-strip')).toBeInTheDocument();
    expect(screen.getByTestId('sante-diagnostic-inspector')).toBeInTheDocument();
    expect(screen.getByTestId('sante-stage-gauge')).toBeInTheDocument();
  });

  it('renders Santé stage with degraded/critical state, issues list, threshold triggers, and safe remediation guidance', async () => {
    const degradedDiag: HealthDiagnostic = {
      source: 'test-health-evaluator',
      evaluated_at: '2026-08-21T18:05:00Z',
      status: 'degraded',
      issues: [
        {
          subsystem: 'cpu',
          severity: 'degraded',
          message: 'CPU usage is sustained above threshold',
          metric_value: '88.5%',
          threshold: '85.0%',
        },
        {
          subsystem: 'disk',
          severity: 'degraded',
          message: 'Root partition is near capacity',
          metric_value: '91.2%',
          threshold: '90.0%',
        },
      ],
      remediation_guidance: [
        {
          subsystem: 'cpu',
          suggestion: 'Identify resource-intensive local processes and close idle background tasks.',
          is_safe_read_only: true,
        },
        {
          subsystem: 'disk',
          suggestion: 'Review temporary local cache files and archives manually.',
          is_safe_read_only: true,
        },
      ],
      snapshot: {
        source: 'test-collector',
        collected_at: '2026-08-21T18:05:00Z',
        is_simulated: false,
        cpu: { usage_percent: 88.5, core_count: 8, brand: 'TestCPU', frequency_mhz: 3200 },
        memory: { total_mb: 16384, used_mb: 8192, free_mb: 8192, usage_percent: 50.0 },
        swap: { total_mb: 4096, used_mb: 1024, usage_percent: 25.0 },
        os: { name: 'Linux', kernel_version: '6.12', os_version: '24.04', host_name: 'test-node', uptime_seconds: 7200 },
        disks: [
          { mount_point: '/', name: 'root', file_system: 'ext4', total_mb: 100000, available_mb: 8800, usage_percent: 91.2, is_removable: false }
        ],
        process_summary: {
          total_processes: 120,
          running_processes: 4,
          top_cpu_processes: [
            { pid: 101, name: 'heavy_worker', cpu_usage_percent: 75.0, memory_mb: 512 }
          ],
          top_memory_processes: [
            { pid: 101, name: 'heavy_worker', cpu_usage_percent: 75.0, memory_mb: 512 }
          ]
        }
      }
    };

    backend.setMockHealthDiagnostic(degradedDiag);

    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/sante' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('sante-stage')).toBeInTheDocument());

    // Health Status Badge indicates DEGRADED
    const statusBadge = screen.getByTestId('sante-status-badge');
    expect(statusBadge).toHaveTextContent(/DEGRADED|DÉGRADÉ/i);

    // Issues list contains the two issues
    const issuesList = screen.getByTestId('sante-issues-list');
    expect(within(issuesList).getByText(/CPU usage is sustained above threshold/i)).toBeInTheDocument();
    expect(within(issuesList).getByText(/88.5%/i)).toBeInTheDocument();
    expect(within(issuesList).getByText(/Root partition is near capacity/i)).toBeInTheDocument();

    // Guidance list contains safe read-only recommendations
    const guidanceList = screen.getByTestId('sante-guidance-list');
    expect(within(guidanceList).getByText(/Identify resource-intensive local processes/i)).toBeInTheDocument();
    expect(within(guidanceList).getByText(/Review temporary local cache files/i)).toBeInTheDocument();
  });

  it('allows manual diagnostic re-run / refresh on Santé stage', async () => {
    let callCount = 0;
    backend.runLocalDiagnostic = async () => {
      callCount += 1;
      return {
        source: 'mock',
        evaluated_at: new Date().toISOString(),
        status: 'normal',
        issues: [],
        remediation_guidance: [],
        snapshot: await backend.getSystemSnapshot(),
      };
    };

    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/sante' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('sante-stage')).toBeInTheDocument());
    expect(callCount).toBeGreaterThanOrEqual(1);

    const prevCount = callCount;
    const refreshBtn = screen.getByTestId('sante-refresh-btn');
    fireEvent.click(refreshBtn);

    await waitFor(() => {
      expect(callCount).toBeGreaterThan(prevCount);
    });
  });

  it('allows manual snapshot refresh on System stage', async () => {
    let callCount = 0;
    const originalGetSnapshot = backend.getSystemSnapshot.bind(backend);
    backend.getSystemSnapshot = async () => {
      callCount += 1;
      return originalGetSnapshot();
    };

    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/system' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('system-stage')).toBeInTheDocument());
    expect(callCount).toBeGreaterThanOrEqual(1);

    const prevCount = callCount;
    const refreshBtn = screen.getByTestId('system-refresh-btn');
    fireEvent.click(refreshBtn);

    await waitFor(() => {
      expect(callCount).toBeGreaterThan(prevCount);
    });
  });

  it('guarantees strictly read-only operations with NO mutating controls on System and Santé stages', async () => {
    render(<App />);

    // 1. Check System stage
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/system' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('system-stage')).toBeInTheDocument());

    const systemStage = screen.getByTestId('system-stage');
    // Ensure no mutating buttons (kill, terminate, delete, restart, reboot, shell, fix, repair, modify)
    expect(within(systemStage).queryByRole('button', { name: /kill|terminate|stop process|reboot|restart|delete|shell|fix/i })).not.toBeInTheDocument();
    expect(within(systemStage).queryByRole('textbox', { name: /shell|terminal|exec/i })).not.toBeInTheDocument();

    // 2. Check Santé stage
    fireEvent.change(cmdInput, { target: { value: '/sante' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('sante-stage')).toBeInTheDocument());

    const santeStage = screen.getByTestId('sante-stage');
    // Ensure no auto-repair, mutate or execution buttons
    expect(within(santeStage).queryByRole('button', { name: /auto-repair|fix all|apply fix|execute|clean disk|kill/i })).not.toBeInTheDocument();
    expect(within(santeStage).queryByText(/cloud sync|remote upload/i)).not.toBeInTheDocument();
  });

  it('preserves Hub, Chat, and Trust=0 console shell while navigating System and Santé', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/system' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => {
      expect(screen.getByText(/TRUST=0 : ACTIVE/i)).toBeInTheDocument();
      expect(screen.getByTestId('right-status-rail')).toBeInTheDocument();
      expect(screen.getByTestId('nav-btn-hub')).toBeInTheDocument();
      expect(screen.getByTestId('nav-btn-chat')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId('nav-btn-hub'));
    await waitFor(() => expect(screen.getByTestId('hub-stage')).toBeInTheDocument());

    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));
    await waitFor(() => expect(screen.getByTestId('chat-stage')).toBeInTheDocument());
  });
});
