import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Studios Rêves et Voix', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('generates a deterministic local dream from a seed prompt', async () => {
    render(<App />);
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/images' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('images-stage')).toBeInTheDocument());

    // Open the Rêves studio
    fireEvent.click(screen.getByRole('button', { name: /RÊVES/i }));
    await waitFor(() => expect(screen.getByTestId('reves-section')).toBeInTheDocument());
    expect(screen.getByText(/AUCUN RÊVE/)).toBeInTheDocument();

    fireEvent.change(screen.getByTestId('dream-prompt-input'), {
      target: { value: 'forêt' },
    });
    fireEvent.click(screen.getByTestId('dream-seed-button'));

    await waitFor(() => expect(screen.getByText(/forêt,/)).toBeInTheDocument());
    // Deterministic: same seed twice gives the same dream id.
    const d1 = await backend.dreamSeed('forêt');
    const d2 = await backend.dreamSeed('forêt');
    expect(d1.id).toBe(d2.id);
  });

  it('shows truthful NON DISPONIBLE for absent voice servers', async () => {
    render(<App />);
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/images' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('images-stage')).toBeInTheDocument());

    fireEvent.click(screen.getByRole('button', { name: /VOIX/i }));
    await waitFor(() => expect(screen.getByTestId('voix-section')).toBeInTheDocument());
    await waitFor(() =>
      expect(screen.getByTestId('voix-section').textContent).toMatch(/NON DISPONIBLE/)
    );
  });
});
