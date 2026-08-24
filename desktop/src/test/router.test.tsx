import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';

describe('App Router', () => {
  it('renders Copper Console hub by default as central command stage', async () => {
    render(<App />);

    // Title / shell header
    expect(screen.getByText('Gaia-OS Copper Console')).toBeInTheDocument();

    // Default stage is Hub with 10-row control rail
    expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    expect(screen.getByTestId('hub-nav-row-hub')).toBeInTheDocument();
    expect(screen.getByTestId('hub-nav-row-chat')).toBeInTheDocument();
    expect(screen.queryByTestId('chat-stage')).not.toBeInTheDocument();
  });

  it('navigates to Chat stage when Chat is selected from Hub rail', async () => {
    render(<App />);

    const chatNav = screen.getByTestId('hub-nav-row-chat');
    fireEvent.click(chatNav);

    await waitFor(() => {
      expect(screen.getByTestId('chat-stage')).toBeInTheDocument();
      expect(screen.queryByTestId('hub-stage')).not.toBeInTheDocument();
    });
  });

  it('navigates back to Hub stage when Hub button is clicked from contextual nav', async () => {
    render(<App />);

    const chatNav = screen.getByTestId('hub-nav-row-chat');
    fireEvent.click(chatNav);

    await waitFor(() => {
      expect(screen.getByTestId('chat-stage')).toBeInTheDocument();
    });

    const hubNav = screen.getByTestId('nav-btn-hub');
    fireEvent.click(hubNav);

    await waitFor(() => {
      expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    });
  });
});
