import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Productivity Routes (Notes, Contacts, Agenda)', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('renders navigation buttons on Hub and navigates to Notes, Contacts, and Agenda', async () => {
    render(<App />);

    expect(screen.getByTestId('hub-nav-row-notes')).toBeInTheDocument();
    expect(screen.getByTestId('hub-nav-row-contacts')).toBeInTheDocument();
    expect(screen.getByTestId('hub-nav-row-agenda')).toBeInTheDocument();
  });

  it('navigates to Notes stage with three-zone Copper Console layout', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-notes'));

    await waitFor(() => {
      expect(screen.getByTestId('notes-stage')).toBeInTheDocument();
      expect(screen.getByTestId('notes-list-panel')).toBeInTheDocument();
      expect(screen.getByTestId('notes-editor-panel')).toBeInTheDocument();
      expect(screen.getByTestId('notes-metadata-rail')).toBeInTheDocument();
    });
  });

  it('navigates to Contacts stage with list, editor, and metadata zones', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-contacts'));

    await waitFor(() => {
      expect(screen.getByTestId('contacts-stage')).toBeInTheDocument();
      expect(screen.getByTestId('contacts-list-panel')).toBeInTheDocument();
      expect(screen.getByTestId('contacts-editor-panel')).toBeInTheDocument();
      expect(screen.getByTestId('contacts-metadata-rail')).toBeInTheDocument();
    });
  });

  it('navigates to Agenda stage with calendar nav, grid, and inspector', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-agenda'));

    await waitFor(() => {
      expect(screen.getByTestId('agenda-stage')).toBeInTheDocument();
      expect(screen.getByTestId('agenda-calendar-nav')).toBeInTheDocument();
      expect(screen.getByTestId('agenda-event-grid')).toBeInTheDocument();
      expect(screen.getByTestId('agenda-event-inspector')).toBeInTheDocument();
    });
  });

  it('supports universal command bar navigation to productivity modules', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');

    fireEvent.change(cmdInput, { target: { value: '/notes' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('notes-stage')).toBeInTheDocument());

    fireEvent.change(cmdInput, { target: { value: '/contacts' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('contacts-stage')).toBeInTheDocument());

    fireEvent.change(cmdInput, { target: { value: '/agenda' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('agenda-stage')).toBeInTheDocument());
  });

  it('archives and unarchives a note without a delete button', async () => {
    await backend.createNote({ title: 'Test Note', content: 'Body text' });
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-notes'));

    await waitFor(() => {
      expect(screen.getByText('Test Note')).toBeInTheDocument();
    });

    const stage = screen.getByTestId('notes-stage');
    expect(within(stage).queryByRole('button', { name: /delete/i })).not.toBeInTheDocument();

    fireEvent.click(screen.getByText('Test Note'));
    fireEvent.click(screen.getByTestId('notes-archive-btn'));

    await waitFor(() => {
      expect(screen.queryByText('Test Note')).not.toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId('notes-show-archived-toggle'));
    await waitFor(() => {
      expect(screen.getByText('Test Note')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByText('Test Note'));
    fireEvent.click(screen.getByTestId('notes-unarchive-btn'));

    fireEvent.click(screen.getByTestId('notes-show-archived-toggle'));
    await waitFor(() => {
      expect(screen.getByText('Test Note')).toBeInTheDocument();
    });
  });

  it('exposes local transfer controls for Notes and Contacts', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-notes'));
    await waitFor(() => expect(screen.getByTestId('notes-stage')).toBeInTheDocument());
    expect(screen.getByTestId('notes-export-btn')).toBeInTheDocument();
    expect(screen.getByTestId('notes-import-btn')).toBeInTheDocument();

    fireEvent.click(screen.getByTestId('nav-btn-contacts'));
    await waitFor(() => expect(screen.getByTestId('contacts-stage')).toBeInTheDocument());
    expect(screen.getByTestId('contacts-export-btn')).toBeInTheDocument();
    expect(screen.getByTestId('contacts-import-btn')).toBeInTheDocument();
  });

  it('offers a local reminder for a future agenda event', async () => {
    await backend.createEvent({
      title: 'Future event',
      start_time: new Date(Date.now() + 60 * 60 * 1000).toISOString(),
    });
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-agenda'));
    await waitFor(() => expect(screen.getAllByText('Future event').length).toBeGreaterThan(0));
    fireEvent.click(screen.getAllByText('Future event')[0]);
    fireEvent.click(screen.getByTestId('agenda-reminder-btn'));

    expect(screen.getByTestId('agenda-reminder-notice')).toHaveTextContent('15 min');
    expect(screen.getByText('RAPPEL ON')).toBeInTheDocument();
  });

  it('does not expose cloud sync controls in productivity modules', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-notes'));
    await waitFor(() => expect(screen.getByTestId('notes-stage')).toBeInTheDocument());
    expect(screen.queryByText(/cloud sync/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/oauth/i)).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('nav-btn-contacts'));
    await waitFor(() => expect(screen.getByTestId('contacts-stage')).toBeInTheDocument());
    expect(screen.queryByText(/cloud sync/i)).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('nav-btn-agenda'));
    await waitFor(() => expect(screen.getByTestId('agenda-stage')).toBeInTheDocument());
    expect(screen.queryByText(/cloud sync/i)).not.toBeInTheDocument();
  });

  it('preserves Hub, Chat, and Trust=0 shell when viewing productivity modules', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-notes'));

    await waitFor(() => {
      expect(screen.getByText(/TRUST=0 : ACTIVE/i)).toBeInTheDocument();
      expect(screen.getByTestId('right-status-rail')).toBeInTheDocument();
      expect(screen.getByTestId('nav-btn-hub')).toBeInTheDocument();
      expect(screen.getByTestId('nav-btn-chat')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId('nav-btn-hub'));
    await waitFor(() => expect(screen.getByTestId('hub-stage')).toBeInTheDocument());

    fireEvent.click(screen.getByTestId('hub-nav-row-chat'));
    await waitFor(() => expect(screen.getByTestId('chat-stage')).toBeInTheDocument());
  });
});
