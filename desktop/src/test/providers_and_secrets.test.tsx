import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Providers Rail & Zero-Secret Leak Invariants', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('renders provider status list with Ollama local and disabled cloud providers', async () => {
    render(<App />);

    // Switch to Chat or Notes to view provider status
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    await waitFor(() => {
      expect(screen.getByTestId('provider-status-ollama')).toBeInTheDocument();
      expect(screen.getByTestId('provider-status-openrouter')).toBeInTheDocument();
      expect(screen.getByTestId('provider-status-compatible_cloud')).toBeInTheDocument();
    });

    // Ollama shows Local / Loopback
    expect(screen.getByTestId('provider-status-ollama')).toHaveTextContent(/local/i);

    // Cloud providers show Requires Confirmation
    expect(screen.getByTestId('provider-status-openrouter')).toHaveTextContent(/Trust=0/i);
  });

  it('allows setting provider credential via password input without displaying key value', async () => {
    render(<App />);

    // Switch to Chat
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    // Click configure button for OpenRouter
    const configBtn = await screen.findByTestId('configure-key-btn-openrouter');
    fireEvent.click(configBtn);

    // Modal opens
    const modal = await screen.findByTestId('credential-modal');
    expect(modal).toBeInTheDocument();

    const keyInput = screen.getByTestId('provider-api-key-input');
    expect(keyInput).toHaveAttribute('type', 'password');

    // Type a secret API key
    const secretKey = 'sk-secret-do-not-leak-12345';
    fireEvent.change(keyInput, { target: { value: secretKey } });

    // Submit key
    const saveBtn = screen.getByTestId('save-credential-btn');
    fireEvent.click(saveBtn);

    // Modal closes
    await waitFor(() => {
      expect(screen.queryByTestId('credential-modal')).not.toBeInTheDocument();
    });

    // Verify secret is NEVER visible in plaintext anywhere in the rendered HTML
    const appHtml = document.body.innerHTML;
    expect(appHtml).not.toContain(secretKey);

    // Provider status updates to the localized configured state.
    await waitFor(() => {
      expect(screen.getByTestId('provider-status-openrouter')).toHaveTextContent(/configuré/i);
    });
  });

  it('allows removing provider credentials cleanly', async () => {
    await backend.setProviderCredential('openrouter', 'sk-initial-key');
    render(<App />);

    // Switch to Chat
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    const deleteKeyBtn = await screen.findByTestId('delete-key-btn-openrouter');
    fireEvent.click(deleteKeyBtn);

    await waitFor(() => {
      expect(screen.getByTestId('provider-status-openrouter')).toHaveTextContent(/aucune clé/i);
    });
  });
});
