import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Gaia-OS Shell Layout & Industrial Hub Navigation', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('renders top copper console header and Hub as sole global navigation authority by default', async () => {
    render(<App />);

    // Header with branding and Trust=0 badge
    expect(screen.getByText(/Gaia-OS Copper Console/i)).toBeInTheDocument();
    expect(screen.getByText(/TRUST=0 : ACTIVE/i)).toBeInTheDocument();

    // On Hub view, HubStage is the sole navigation authority (no duplicate App.tsx nav rail)
    expect(screen.queryByTestId('left-context-nav')).not.toBeInTheDocument();
    expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    expect(screen.getByTestId('hub-gaia-nav')).toBeInTheDocument();

    // Universal Command Input in header
    expect(screen.getByTestId('universal-command-input')).toBeInTheDocument();
  });

  it('navigates from Hub to Chat stage using Hub control rail and back using left context nav', async () => {
    render(<App />);

    expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    expect(screen.queryByTestId('chat-stage')).not.toBeInTheDocument();

    // Click Chat on Hub's 10-row control rail (Row 02)
    const hubChatBtn = screen.getByTestId('hub-nav-row-chat');
    fireEvent.click(hubChatBtn);

    await waitFor(() => {
      expect(screen.getByTestId('chat-stage')).toBeInTheDocument();
      expect(screen.queryByTestId('hub-stage')).not.toBeInTheDocument();
    });

    // In Chat module, contextual nav rail is active
    const leftNav = screen.getByTestId('left-context-nav');
    expect(leftNav).toBeInTheDocument();

    const hubBtn = screen.getByTestId('nav-btn-hub');
    fireEvent.click(hubBtn);

    await waitFor(() => {
      expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
      expect(screen.queryByTestId('left-context-nav')).not.toBeInTheDocument();
    });
  });

  it('supports universal command bar navigation commands (/chat, /hub, /new)', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');

    // Type /chat and press Enter
    fireEvent.change(cmdInput, { target: { value: '/chat' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => {
      expect(screen.getByTestId('chat-stage')).toBeInTheDocument();
    });

    // Type /hub and press Enter
    fireEvent.change(cmdInput, { target: { value: '/hub' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => {
      expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    });
  });

  it('exposes secondary modules directly from the Hub', async () => {
    render(<App />);

    for (const route of ['images', 'skills', 'integrations', 'ops']) {
      expect(screen.getByTestId(`hub-nav-secondary-${route}`)).toBeInTheDocument();
    }

    fireEvent.click(screen.getByTestId('hub-nav-secondary-ops'));

    await waitFor(() => {
      expect(screen.getByTestId('ops-stage')).toBeInTheDocument();
      expect(screen.queryByTestId('hub-stage')).not.toBeInTheDocument();
    });
  });

  it('toggles right rail collapse on productivity routes where external rail is mounted', async () => {
    render(<App />);

    // Navigate to Notes via Hub
    fireEvent.click(screen.getByTestId('hub-nav-row-notes'));

    await waitFor(() => {
      expect(screen.getByTestId('notes-stage')).toBeInTheDocument();
    });

    const toggleRailBtn = screen.getByTestId('toggle-right-rail-btn');
    expect(toggleRailBtn).toBeInTheDocument();

    const rightRail = screen.getByTestId('right-status-rail');
    expect(rightRail).not.toHaveClass('collapsed');

    // Click collapse button
    fireEvent.click(toggleRailBtn);
    expect(rightRail).toHaveClass('collapsed');

    // Click again to expand
    fireEvent.click(toggleRailBtn);
    expect(rightRail).not.toHaveClass('collapsed');
  });
});
