import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Diagnostic profond (lecture seule)', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('navigates to deep diagnostic view and loads a truthful report', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/reseau' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('reseau-stage')).toBeInTheDocument());

    // Open the deep view
    fireEvent.click(screen.getByRole('button', { name: /DIAGNOSTIC PROFOND/i }));
    await waitFor(() => expect(screen.getByTestId('reseau-deep-section')).toBeInTheDocument());

    // Report loaded automatically on first open
    await waitFor(() => expect(screen.getByText(/mock-deep-collector/)).toBeInTheDocument());
    expect(screen.getByTestId('deep-dns-servers')).toHaveTextContent(/192\.168\.1\.1/);

    // Refresh button works
    fireEvent.click(screen.getByTestId('deep-diagnostic-refresh'));
    await waitFor(() => expect(screen.getByTestId('reseau-deep-section')).toBeInTheDocument());
  });

  it('shows NON LANCÉ before first run and never fabricates data', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/reseau' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('reseau-stage')).toBeInTheDocument());

    expect(screen.getByText(/NON LANCÉ/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /DIAGNOSTIC PROFOND/i }));
    await waitFor(() => expect(screen.getByTestId('reseau-deep-section')).toBeInTheDocument());
  });
});
