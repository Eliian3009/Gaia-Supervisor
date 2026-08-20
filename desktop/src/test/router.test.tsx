import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';

describe('App Router', () => {
  it('renders Copper Console hub by default with only Hub and Chat routes', async () => {
    render(<App />);

    // Title / shell header
    expect(screen.getByText('Gaia-OS Copper Console')).toBeInTheDocument();

    // Navigation rail has Hub and Chat buttons
    const hubNav = screen.getByTestId('nav-btn-hub');
    const chatNav = screen.getByTestId('nav-btn-chat');
    expect(hubNav).toBeInTheDocument();
    expect(chatNav).toBeInTheDocument();

    // Default stage is Hub
    expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    expect(screen.queryByTestId('chat-stage')).not.toBeInTheDocument();
  });

  it('navigates to Chat stage when Chat button is clicked', async () => {
    render(<App />);

    const chatNav = screen.getByTestId('nav-btn-chat');
    fireEvent.click(chatNav);

    await waitFor(() => {
      expect(screen.getByTestId('chat-stage')).toBeInTheDocument();
      expect(screen.queryByTestId('hub-stage')).not.toBeInTheDocument();
    });
  });

  it('navigates back to Hub stage when Hub button is clicked', async () => {
    render(<App />);

    const chatNav = screen.getByTestId('nav-btn-chat');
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
