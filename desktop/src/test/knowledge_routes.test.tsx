import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Knowledge Routes (Fichiers, Savoir)', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('renders navigation buttons on Hub and navigates to Fichiers and Savoir', async () => {
    render(<App />);

    expect(screen.getByTestId('hub-nav-row-fichiers')).toBeInTheDocument();
    expect(screen.getByTestId('hub-nav-row-savoir')).toBeInTheDocument();
  });

  it('navigates to Fichiers stage with workspace tree, file list, and index status', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));

    await waitFor(() => {
      expect(screen.getByTestId('fichiers-stage')).toBeInTheDocument();
      expect(screen.getByTestId('fichiers-workspace-panel')).toBeInTheDocument();
      expect(screen.getByTestId('fichiers-file-list-panel')).toBeInTheDocument();
      expect(screen.getByTestId('fichiers-index-rail')).toBeInTheDocument();
    });
  });

  it('navigates to Savoir stage with filters, search results, and source inspector', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-savoir'));

    await waitFor(() => {
      expect(screen.getByTestId('savoir-stage')).toBeInTheDocument();
      expect(screen.getByTestId('savoir-filter-panel')).toBeInTheDocument();
      expect(screen.getByTestId('savoir-results-panel')).toBeInTheDocument();
      expect(screen.getByTestId('savoir-source-rail')).toBeInTheDocument();
    });
  });

  it('supports universal command bar navigation to knowledge modules', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');

    fireEvent.change(cmdInput, { target: { value: '/fichiers' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('fichiers-stage')).toBeInTheDocument());

    fireEvent.change(cmdInput, { target: { value: '/savoir' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('savoir-stage')).toBeInTheDocument());
  });

  it('registers a workspace explicitly and lists it in Fichiers', async () => {
    render(<App />);
    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));

    const pathInput = await screen.findByTestId('fichiers-workspace-path-input');
    fireEvent.change(pathInput, { target: { value: '/tmp/gaia-workspace' } });
    fireEvent.click(screen.getByTestId('fichiers-register-workspace-btn'));

    await waitFor(() => {
      expect(screen.getByText('/tmp/gaia-workspace')).toBeInTheDocument();
    });
  });

  it('shows index status after indexing a registered workspace', async () => {
    const ws = await backend.registerWorkspace('/tmp/gaia-docs', 'Docs');
    await backend.indexWorkspace(ws.id);

    render(<App />);
    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));

    await waitFor(() => {
      expect(screen.getByText('Docs')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByText('Docs'));

    await waitFor(() => {
      expect(screen.getByTestId('fichiers-index-status')).toBeInTheDocument();
      expect(screen.getByTestId('fichiers-index-status')).toHaveTextContent(/files indexed/i);
    });
  });

  it('renders Savoir search results for indexed content', async () => {
    const ws = await backend.registerWorkspace('/tmp/gaia-knowledge', 'Knowledge');
    await backend.indexWorkspace(ws.id);

    render(<App />);
    fireEvent.click(screen.getByTestId('hub-nav-row-savoir'));

    const searchInput = await screen.findByTestId('savoir-search-input');
    fireEvent.change(searchInput, { target: { value: 'readme' } });
    fireEvent.click(screen.getByTestId('savoir-search-btn'));

    await waitFor(() => {
      const resultsList = screen.getByTestId('savoir-results-list');
      expect(resultsList).toBeInTheDocument();
      expect(within(resultsList).getAllByText(/readme\.md/i).length).toBeGreaterThan(0);
    });
  });

  it('does not expose cloud sync controls in knowledge modules', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));
    await waitFor(() => expect(screen.getByTestId('fichiers-stage')).toBeInTheDocument());
    expect(screen.queryByText(/cloud sync/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/oauth/i)).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('nav-btn-savoir'));
    await waitFor(() => expect(screen.getByTestId('savoir-stage')).toBeInTheDocument());
    expect(screen.queryByText(/cloud sync/i)).not.toBeInTheDocument();
  });

  it('does not expose delete actions in knowledge modules', async () => {
    const ws = await backend.registerWorkspace('/tmp/gaia-local-docs', 'LocalDocs');
    await backend.indexWorkspace(ws.id);

    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));
    const fichiersStage = await screen.findByTestId('fichiers-stage');
    expect(within(fichiersStage).queryByRole('button', { name: /delete/i })).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('nav-btn-savoir'));
    const savoirStage = await screen.findByTestId('savoir-stage');
    expect(within(savoirStage).queryByRole('button', { name: /delete/i })).not.toBeInTheDocument();
  });

  it('does not show raw file content in knowledge audit metadata', async () => {
    const secretContent = 'super_secret_file_content_xyz_12345';
    const ws = await backend.registerWorkspace('/tmp/gaia-audit-test', 'AuditTest');
    await backend.seedIndexedFile(ws.id, 'secret.txt', secretContent);

    render(<App />);
    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));
    await waitFor(() => screen.getByText('AuditTest'));
    fireEvent.click(screen.getByText('AuditTest'));

    const rail = await screen.findByTestId('fichiers-index-rail');
    expect(within(rail).queryByText(secretContent)).not.toBeInTheDocument();
    expect(within(rail).getByText(/aucun contenu brut/i)).toBeInTheDocument();
  });

  it('previews the selected indexed file and reindexes it individually', async () => {
    const ws = await backend.registerWorkspace('/tmp/gaia-preview', 'Preview');
    const seeded = await backend.seedIndexedFile(ws.id, 'guide.md', '# Guide local\n\nContenu de démonstration.');
    const getIndexedFileSpy = vi.spyOn(backend, 'getIndexedFile');
    const indexWorkspaceFileSpy = vi.spyOn(backend, 'indexWorkspaceFile');

    render(<App />);
    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));
    fireEvent.click(await screen.findByText('Preview'));

    const fileButton = await screen.findByRole('button', { name: /guide\.md/i });
    fireEvent.click(fileButton);

    await waitFor(() => {
      expect(getIndexedFileSpy).toHaveBeenCalledWith(ws.id, seeded.id);
      expect(screen.getByTestId('fichiers-file-preview')).toHaveTextContent('Contenu de démonstration.');
    });

    fireEvent.click(screen.getByTestId('fichiers-reindex-file-btn'));

    await waitFor(() => {
      expect(indexWorkspaceFileSpy).toHaveBeenCalledWith(ws.id, 'guide.md');
      expect(screen.getByTestId('fichiers-file-preview')).toHaveTextContent(/guide\.md/i);
    });
  });

  it('preserves Hub, Chat, and Trust=0 shell when viewing knowledge modules', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('hub-nav-row-fichiers'));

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
