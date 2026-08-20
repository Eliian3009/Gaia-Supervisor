import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Copper Console App Shell Layout & Navigation', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('renders 3-zone layout with header, left context nav, center stage, and right status rail', async () => {
    render(<App />);

    // Header with branding and Trust=0 badge
    expect(screen.getByText(/Gaia-OS Copper Console/i)).toBeInTheDocument();
    expect(screen.getByText(/TRUST=0 : ACTIVE/i)).toBeInTheDocument();

    // Left Navigation zone
    const leftNav = screen.getByTestId('left-context-nav');
    expect(leftNav).toBeInTheDocument();
    expect(screen.getByTestId('nav-btn-hub')).toBeInTheDocument();
    expect(screen.getByTestId('nav-btn-chat')).toBeInTheDocument();

    // Center Stage zone
    const centerStage = screen.getByTestId('center-command-stage');
    expect(centerStage).toBeInTheDocument();

    // Universal Command Input
    expect(screen.getByTestId('universal-command-input')).toBeInTheDocument();

    // Right Status & Audit Rail zone
    const rightRail = screen.getByTestId('right-status-rail');
    expect(rightRail).toBeInTheDocument();
  });

  it('navigates between Hub and Chat stage using left navigation', async () => {
    render(<App />);

    expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    expect(screen.queryByTestId('chat-stage')).not.toBeInTheDocument();

    const chatBtn = screen.getByTestId('nav-btn-chat');
    fireEvent.click(chatBtn);

    await waitFor(() => {
      expect(screen.getByTestId('chat-stage')).toBeInTheDocument();
      expect(screen.queryByTestId('hub-stage')).not.toBeInTheDocument();
    });

    const hubBtn = screen.getByTestId('nav-btn-hub');
    fireEvent.click(hubBtn);

    await waitFor(() => {
      expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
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

  it('toggles right rail collapse for responsive viewports', async () => {
    render(<App />);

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
