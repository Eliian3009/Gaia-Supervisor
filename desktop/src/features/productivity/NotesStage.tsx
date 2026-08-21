import { useCallback, useEffect, useState } from 'react';
import { Note } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ProductivityMetadataRail } from './ProductivityMetadataRail';

export interface NotesStageProps {
  onAuditLogUpdated?: () => void;
}

export function NotesStage({ onAuditLogUpdated }: NotesStageProps) {
  const backend = getTauriBackend();
  const [notes, setNotes] = useState<Note[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showArchived, setShowArchived] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [draftTitle, setDraftTitle] = useState('');
  const [draftContent, setDraftContent] = useState('');

  const selectedNote = notes.find((n) => n.id === selectedId) ?? null;

  const loadNotes = useCallback(async () => {
    const items = searchQuery.trim()
      ? await backend.searchNotes(searchQuery.trim(), showArchived)
      : await backend.listNotes(showArchived);
    setNotes(items);
    if (selectedId && !items.find((n) => n.id === selectedId)) {
      setSelectedId(items[0]?.id ?? null);
    }
  }, [backend, searchQuery, showArchived, selectedId]);

  useEffect(() => {
    loadNotes();
  }, [loadNotes]);

  useEffect(() => {
    if (selectedNote) {
      setDraftTitle(selectedNote.title);
      setDraftContent(selectedNote.content);
    } else {
      setDraftTitle('');
      setDraftContent('');
    }
  }, [selectedNote?.id, selectedNote?.title, selectedNote?.content]);

  const handleCreate = async () => {
    const created = await backend.createNote({
      title: 'Untitled Note',
      content: '',
    });
    await loadNotes();
    setSelectedId(created.id);
    await onAuditLogUpdated?.();
  };

  const handleSave = async () => {
    if (!selectedNote) return;
    await backend.updateNote(selectedNote.id, {
      title: draftTitle,
      content: draftContent,
    });
    await loadNotes();
    await onAuditLogUpdated?.();
  };

  const handleArchiveToggle = async () => {
    if (!selectedNote) return;
    if (selectedNote.archived) {
      await backend.unarchiveNote(selectedNote.id);
    } else {
      await backend.archiveNote(selectedNote.id);
    }
    await loadNotes();
    await onAuditLogUpdated?.();
  };

  return (
    <div className="productivity-stage" data-testid="notes-stage">
      <aside className="productivity-list-panel" data-testid="notes-list-panel">
        <div className="productivity-panel-header">
          <span className="productivity-panel-title">NOTES</span>
          <button
            type="button"
            className="btn-copper-primary btn-sm"
            data-testid="notes-new-btn"
            onClick={handleCreate}
          >
            + NEW
          </button>
        </div>
        <input
          type="search"
          className="copper-input productivity-search"
          placeholder="Search notes..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          aria-label="Search notes"
        />
        <label className="productivity-toggle-row">
          <input
            type="checkbox"
            data-testid="notes-show-archived-toggle"
            checked={showArchived}
            onChange={(e) => setShowArchived(e.target.checked)}
          />
          <span>Show archived</span>
        </label>
        <ul className="productivity-item-list">
          {notes.map((note) => (
            <li key={note.id}>
              <button
                type="button"
                className={`productivity-list-item ${note.id === selectedId ? 'active' : ''} ${note.archived ? 'archived' : ''}`}
                onClick={() => setSelectedId(note.id)}
              >
                <span className="item-title">{note.title || 'Untitled'}</span>
                {note.archived && <span className="item-badge">ARCHIVED</span>}
              </button>
            </li>
          ))}
        </ul>
      </aside>

      <section className="productivity-editor-panel" data-testid="notes-editor-panel">
        {selectedNote ? (
          <>
            <div className="productivity-editor-toolbar">
              <span className="productivity-editor-label">EDITOR</span>
              <div className="productivity-editor-actions">
                <button type="button" className="btn-copper-secondary btn-sm" onClick={handleSave}>
                  SAVE
                </button>
                {selectedNote.archived ? (
                  <button
                    type="button"
                    className="btn-copper-secondary btn-sm"
                    data-testid="notes-unarchive-btn"
                    aria-label="Unarchive note"
                    onClick={handleArchiveToggle}
                  >
                    UNARCHIVE
                  </button>
                ) : (
                  <button
                    type="button"
                    className="btn-copper-secondary btn-sm"
                    data-testid="notes-archive-btn"
                    aria-label="Archive note"
                    onClick={handleArchiveToggle}
                  >
                    ARCHIVE
                  </button>
                )}
              </div>
            </div>
            <input
              type="text"
              className="copper-input productivity-title-input"
              value={draftTitle}
              onChange={(e) => setDraftTitle(e.target.value)}
              aria-label="Note title"
            />
            <textarea
              className="copper-input productivity-content-input"
              value={draftContent}
              onChange={(e) => setDraftContent(e.target.value)}
              aria-label="Note content"
            />
          </>
        ) : (
          <div className="productivity-empty-state">
            <span>Select or create a note</span>
          </div>
        )}
      </section>

      <ProductivityMetadataRail
        testId="notes-metadata-rail"
        title="NOTE INSPECTOR"
        archived={selectedNote?.archived ?? false}
        fields={
          selectedNote
            ? [
                { label: 'ID', value: selectedNote.id },
                { label: 'CREATED', value: selectedNote.created_at },
                { label: 'UPDATED', value: selectedNote.updated_at },
                { label: 'TAGS', value: selectedNote.tags.join(', ') || '—' },
              ]
            : [{ label: 'STATUS', value: 'No note selected' }]
        }
      />
    </div>
  );
}
