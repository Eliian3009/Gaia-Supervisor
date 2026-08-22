import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Déchiffrement autorisé (clé préexistante uniquement)', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('refuses a file without vault key with truthful banner — never confirmable', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/connexion' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('connexion-stage')).toBeInTheDocument());

    await waitFor(() => expect(screen.getByTestId('decrypt-autorise-section')).toBeInTheDocument());

    fireEvent.change(screen.getByTestId('decrypt-file-input'), {
      target: { value: 'C:/data/secret.age' },
    });
    fireEvent.change(screen.getByTestId('decrypt-dest-input'), {
      target: { value: 'C:/data/out.dec' },
    });
    fireEvent.click(screen.getByTestId('decrypt-preview-button'));

    await waitFor(() => expect(screen.getByTestId('decrypt-preview-panel')).toBeInTheDocument());
    await waitFor(() => expect(screen.getByTestId('decrypt-refusal-banner')).toBeInTheDocument());
    expect(screen.getByTestId('decrypt-refusal-banner').textContent).toMatch(
      /AUCUNE CLÉ AUTORISÉE|NON DISPONIBLE/
    );

    // No token request button may appear.
    expect(screen.queryByTestId('decrypt-draft-button')).not.toBeInTheDocument();
  });
});
