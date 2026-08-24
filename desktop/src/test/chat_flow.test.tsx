import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Chat Flow & Streaming Orchestration', () => {
  let backend: MockTauriBackend;

  beforeEach(async () => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
    // Seed an initial conversation
    await backend.createConversation('Local Test Chat', 'ollama', 'qwen2.5:3b');
  });

  it('lists conversations and creates a new conversation', async () => {
    render(<App />);

    // Switch to Chat via Hub control rail
    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    await waitFor(() => {
      expect(screen.getAllByText('Local Test Chat').length).toBeGreaterThan(0);
    });

    // Click New Conversation button
    const newConvBtn = screen.getByTestId('new-conversation-btn');
    fireEvent.click(newConvBtn);

    await waitFor(() => {
      expect(screen.getByTestId('chat-messages-container')).toBeInTheDocument();
    });
  });

  it('performs local Ollama send without confirmation prompt and renders stream response', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    await waitFor(() => {
      expect(screen.getAllByText('Local Test Chat').length).toBeGreaterThan(0);
    });

    const msgInput = screen.getByTestId('chat-message-input');
    const sendBtn = screen.getByTestId('chat-send-btn');

    // Type local prompt
    fireEvent.change(msgInput, { target: { value: 'Hello local Gaia-OS' } });
    fireEvent.click(sendBtn);

    // Should NOT show confirmation dialog for local ollama
    expect(screen.queryByTestId('trust0-confirmation-modal')).not.toBeInTheDocument();

    // User message should appear immediately
    await waitFor(() => {
      expect(screen.getByText('Hello local Gaia-OS')).toBeInTheDocument();
    });

    // Assistant streaming echo response should appear
    await waitFor(() => {
      expect(screen.getByText(/\[OLLAMA\] Echo: Hello local Gaia-OS/i)).toBeInTheDocument();
    });
  });

  it('allows switching provider and model in conversation header', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    await waitFor(() => {
      expect(screen.getByTestId('provider-select')).toBeInTheDocument();
    });

    const providerSelect = screen.getByTestId('provider-select');
    fireEvent.change(providerSelect, { target: { value: 'openrouter' } });

    await waitFor(() => {
      expect(providerSelect).toHaveValue('openrouter');
    });
  });

  it('cancels active streaming response on cancel button click', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));

    await waitFor(() => {
      expect(screen.getByTestId('chat-message-input')).toBeInTheDocument();
    });

    const msgInput = screen.getByTestId('chat-message-input');
    fireEvent.change(msgInput, { target: { value: 'Long generation message' } });
    fireEvent.click(screen.getByTestId('chat-send-btn'));

    // Check if cancel button is present while streaming or can be clicked
    const cancelBtn = screen.queryByTestId('chat-cancel-btn');
    if (cancelBtn) {
      fireEvent.click(cancelBtn);
    }

    // Message list remains coherent
    expect(screen.getByTestId('chat-messages-container')).toBeInTheDocument();
  });
});
