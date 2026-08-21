import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Shared Industrial Module UI Kit Landmarks across Productivity Routes', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  const routes = [
    { name: 'Notes', navTestId: 'nav-btn-notes', stageTestId: 'notes-stage' },
    { name: 'Contacts', navTestId: 'nav-btn-contacts', stageTestId: 'contacts-stage' },
    { name: 'Agenda', navTestId: 'nav-btn-agenda', stageTestId: 'agenda-stage' },
    { name: 'Fichiers', navTestId: 'nav-btn-fichiers', stageTestId: 'fichiers-stage' },
    { name: 'Savoir', navTestId: 'nav-btn-savoir', stageTestId: 'savoir-stage' },
  ];

  routes.forEach(({ name, navTestId, stageTestId }) => {
    it(`renders shared Industrial UI Kit landmarks on ${name} stage`, async () => {
      // Seed mock data so items render in control rails
      await backend.createNote({ title: 'Note Alpha', content: 'Content' });
      await backend.createContact({ name: 'Contact Alpha' });
      await backend.createEvent({ title: 'Event Alpha', start_time: new Date().toISOString() });
      await backend.registerWorkspace('/tmp/workspace-alpha', 'Workspace Alpha');

      render(<App />);

      fireEvent.click(screen.getByTestId(navTestId));

      await waitFor(() => {
        expect(screen.getByTestId(stageTestId)).toBeInTheDocument();
      });

      // 1. IndustrialFrame: Continuous copper chassis with screw rivets and masthead plate
      const frame = screen.getByTestId(`${stageTestId}-frame`);
      expect(frame).toBeInTheDocument();
      expect(frame).toHaveClass('industrial-copper-frame');
      expect(frame.querySelectorAll('.screw-rivet').length).toBe(4);
      expect(frame.querySelector('.industrial-masthead')).toBeInTheDocument();

      // 2. ControlRail: Numbered vertical controls rail with plate header and items
      const controlRail = screen.getByTestId(`${stageTestId}-control-rail`);
      expect(controlRail).toBeInTheDocument();
      expect(controlRail).toHaveClass('industrial-control-rail');
      expect(controlRail.querySelector('.control-rail-header')).toBeInTheDocument();
      expect(controlRail.querySelectorAll('.control-rail-item').length).toBeGreaterThan(0);

      // 3. CRTPanel: Clear readable central display with bezel, scanlines, and header
      const crtPanel = screen.getByTestId(`${stageTestId}-crt-panel`);
      expect(crtPanel).toBeInTheDocument();
      expect(crtPanel).toHaveClass('industrial-crt-panel');
      expect(crtPanel.querySelector('.crt-screen-glass')).toBeInTheDocument();

      // 4. InstrumentStrip: Lower status instruments with indicators and telemetry readouts
      const instrumentStrip = screen.getByTestId(`${stageTestId}-instrument-strip`);
      expect(instrumentStrip).toBeInTheDocument();
      expect(instrumentStrip).toHaveClass('industrial-instrument-strip');
      expect(instrumentStrip).toHaveAttribute('role', 'region');

      // 5. AnalogGauge: Hardware gauge unit with meter role and ARIA attributes
      const gauge = screen.getByTestId(`${stageTestId}-gauge`);
      expect(gauge).toBeInTheDocument();
      expect(gauge).toHaveAttribute('role', 'meter');
      expect(gauge).toHaveAttribute('aria-valuenow');

      // 6. ModuleCockpitLayout: Three-zone composition (rail, cockpit center, inspector/status)
      const cockpit = screen.getByTestId(`${stageTestId}-cockpit`);
      expect(cockpit).toBeInTheDocument();
      expect(cockpit).toHaveClass('industrial-module-cockpit');
    });
  });
});
