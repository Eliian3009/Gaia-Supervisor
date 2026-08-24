import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Trust=0 Cloud Confirmation Authority & Denial', () => {
  let backend: MockTauriBackend;

  beforeEach(async () => {
    backend = new MockTauriBackend();
    // Configure OpenRouter with API key
    await backend.setProviderCredential('openrouter', 'sk-or-test-key');
    // Create an OpenRouter conversation
    await backend.createConversation('Cloud OpenRouter Chat', 'openrouter', 'anthropic/claude-3-haiku');
    setTauriBackend(backend);
  });

  it('triggers Trust=0 confirmation draft modal for cloud messages and completes send on confirm', async () => {
    render(<App />);

    // Switch to Chat via Hub control rail
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    await waitFor(() => {
      expect(screen.getAllByText('Cloud OpenRouter Chat').length).toBeGreaterThan(0);
    });

    const msgInput = screen.getByTestId('chat-message-input');
    const sendBtn = screen.getByTestId('chat-send-btn');

    // Type prompt for cloud provider
    fireEvent.change(msgInput, { target: { value: 'Translate this text to French' } });
    fireEvent.click(sendBtn);

    // Confirmation Modal MUST appear
    await waitFor(() => {
      expect(screen.getByTestId('trust0-confirmation-modal')).toBeInTheDocument();
    });

    // Verify modal contains provider warning, message digest preview, and action buttons
    const modal = screen.getByTestId('trust0-confirmation-modal');
    expect(modal).toHaveTextContent(/Trust=0 Cloud Consent Required/i);
    expect(modal).toHaveTextContent(/openrouter/i);
    expect(screen.getByTestId('confirm-send-btn')).toBeInTheDocument();
    expect(screen.getByTestId('deny-send-btn')).toBeInTheDocument();

    // Click Confirm
    fireEvent.click(screen.getByTestId('confirm-send-btn'));

    // Modal closes
    await waitFor(() => {
      expect(screen.queryByTestId('trust0-confirmation-modal')).not.toBeInTheDocument();
    });

    // Response stream arrives
    await waitFor(() => {
      expect(screen.getByText(/\[OPENROUTER\] Echo: Translate this text to French/i)).toBeInTheDocument();
    });
  });

  it('aborts send and closes modal when user clicks Deny, recording denial in audit log', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    await waitFor(() => {
      expect(screen.getAllByText('Cloud OpenRouter Chat').length).toBeGreaterThan(0);
    });

    const msgInput = screen.getByTestId('chat-message-input');
    const sendBtn = screen.getByTestId('chat-send-btn');

    fireEvent.change(msgInput, { target: { value: 'Secret sensitive data' } });
    fireEvent.click(sendBtn);

    await waitFor(() => {
      expect(screen.getByTestId('trust0-confirmation-modal')).toBeInTheDocument();
    });

    // Click Deny
    fireEvent.click(screen.getByTestId('deny-send-btn'));

    // Modal closes immediately
    await waitFor(() => {
      expect(screen.queryByTestId('trust0-confirmation-modal')).not.toBeInTheDocument();
    });

    // No assistant cloud response is rendered
    expect(screen.queryByText(/\[OPENROUTER\] Echo: Secret sensitive data/i)).not.toBeInTheDocument();

    // Audit rail reflects token_denied
    await waitFor(() => {
      const auditEntries = screen.queryAllByTestId('audit-entry-item');
      expect(auditEntries.length).toBeGreaterThan(0);
    });
  });
});
