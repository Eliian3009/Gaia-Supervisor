import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { App } from '../App';

describe('App Router', () => {
  it('renders Copper Console hub by default with only Hub and Chat routes', () => {
    render(<App />);

    // Title / shell header
    expect(screen.getByText(/gaia-os/i)).toBeInTheDocument();

    // Navigation rail has Hub and Chat buttons
    const hubNav = screen.getByRole('button', { name: /hub/i });
    const chatNav = screen.getByRole('button', { name: /chat/i });
    expect(hubNav).toBeInTheDocument();
    expect(chatNav).toBeInTheDocument();

    // Default stage is Hub
    expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
    expect(screen.queryByTestId('chat-stage')).not.toBeInTheDocument();
  });

  it('navigates to Chat stage when Chat button is clicked', () => {
    render(<App />);

    const chatNav = screen.getByRole('button', { name: /chat/i });
    fireEvent.click(chatNav);

    expect(screen.getByTestId('chat-stage')).toBeInTheDocument();
    expect(screen.queryByTestId('hub-stage')).not.toBeInTheDocument();
  });

  it('navigates back to Hub stage when Hub button is clicked', () => {
    render(<App />);

    const chatNav = screen.getByRole('button', { name: /chat/i });
    fireEvent.click(chatNav);
    expect(screen.getByTestId('chat-stage')).toBeInTheDocument();

    const hubNav = screen.getByRole('button', { name: /hub/i });
    fireEvent.click(hubNav);
    expect(screen.getByTestId('hub-stage')).toBeInTheDocument();
  });
});
