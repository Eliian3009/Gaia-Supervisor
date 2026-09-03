import { useCallback, useEffect, useRef, useState } from 'react';
import { Note } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ProductivityMetadataRail } from './ProductivityMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
  OperationNotice,
} from '../../components/industrial';
import { downloadJson, readJsonFile } from '../../utils/local-data-transfer';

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
  const [error, setError] = useState<string | null>(null);
  const importInputRef = useRef<HTMLInputElement>(null);

  const selectedNote = notes.find((n) => n.id === selectedId) ?? null;

  const loadNotes = useCallback(async () => {
    try {
      const items = searchQuery.trim()
        ? await backend.searchNotes(searchQuery.trim(), showArchived)
        : await backend.listNotes(showArchived);
      setNotes(items);
      if (selectedId && !items.find((n) => n.id === selectedId)) setSelectedId(items[0]?.id ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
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
    try {
      setError(null);
      const created = await backend.createNote({ title: 'Untitled Note', content: '' });
      await loadNotes();
      setSelectedId(created.id);
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleSave = async () => {
    if (!selectedNote) return;
    try {
      setError(null);
      await backend.updateNote(selectedNote.id, { title: draftTitle, content: draftContent });
      await loadNotes();
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleArchiveToggle = async () => {
    if (!selectedNote) return;
    try {
      setError(null);
      if (selectedNote.archived) await backend.unarchiveNote(selectedNote.id);
      else await backend.archiveNote(selectedNote.id);
      await loadNotes();
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleImport = async (file: File | undefined) => {
    if (!file) return;
    try {
      setError(null);
      const payload = await readJsonFile(file);
      if (!Array.isArray(payload)) throw new Error('Le fichier doit contenir une liste de notes.');
      const imported = payload.filter(
        (item): item is { title: string; content: string; tags?: string[] } =>
          typeof item === 'object' && item !== null &&
          typeof item.title === 'string' && typeof item.content === 'string' &&
          (item.tags === undefined || (Array.isArray(item.tags) && item.tags.every((tag: unknown) => typeof tag === 'string')))
      );
      if (imported.length !== payload.length) {
        throw new Error('Une ou plusieurs notes sont invalides (titre et contenu requis).');
      }
      for (const note of imported) {
        await backend.createNote({ title: note.title, content: note.content, tags: note.tags });
      }
      await loadNotes();
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      if (importInputRef.current) importInputRef.current.value = '';
    }
  };

  // Build items for ControlRail
  const controlRailItems = notes.map((note, index) => ({
    id: note.id,
    index: String(index + 1).padStart(2, '0'),
    icon: '📝',
    label: note.title || 'Untitled',
    status: note.archived ? 'ARCHIVÉ' : 'ACTIF',
    archived: note.archived,
    active: note.id === selectedId,
    badge: note.archived ? 'ARCHIVED' : undefined,
    onClick: () => setSelectedId(note.id),
  }));

  const activeNotesCount = notes.filter((n) => !n.archived).length;
  const wordCount = selectedNote
    ? selectedNote.content.trim().split(/\s+/).filter(Boolean).length
    : 0;
  const charCount = selectedNote ? selectedNote.content.length : 0;

  return (
    <div className="productivity-stage" data-testid="notes-stage">
      <IndustrialFrame
        testId="notes-stage-frame"
        title="GAIA-OS · MODULE NOTES INDUSTRIEL"
        subtitle="MÉMOIRE LOCALE · PERSISTANCE SQLITE WAL · ARCHITECTURE TRUST=0"
        serialBadge="NOTE-SYS // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Notes"
      >
        <ModuleCockpitLayout
          testId="notes-stage-cockpit"
          leftRail={
            <aside className="productivity-list-panel" data-testid="notes-list-panel">
              <ControlRail
                testId="notes-stage-control-rail"
                title="REGISTRE NOTES"
                items={controlRailItems}
                headerAction={
                  <div className="productivity-transfer-actions">
                    <button
                      type="button"
                      className="btn-copper-primary btn-sm"
                      data-testid="notes-new-btn"
                      onClick={handleCreate}
                      aria-label="Créer une note"
                    >
                      + NEW
                    </button>
                    <button
                      type="button"
                      className="btn-copper-secondary btn-sm"
                      data-testid="notes-export-btn"
                      onClick={() => downloadJson('gaia-notes.json', notes)}
                    >
                      EXPORT
                    </button>
                    <button
                      type="button"
                      className="btn-copper-secondary btn-sm"
                      data-testid="notes-import-btn"
                      onClick={() => importInputRef.current?.click()}
                    >
                      IMPORT
                    </button>
                    <input
                      ref={importInputRef}
                      type="file"
                      accept="application/json,.json"
                      className="sr-only"
                      data-testid="notes-import-input"
                      onChange={(event) => void handleImport(event.target.files?.[0])}
                    />
                  </div>
                }
                searchBar={
                  <input
                    type="search"
                    className="copper-input productivity-search"
                    placeholder="Rechercher une note…"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    aria-label="Rechercher des notes"
                  />
                }
                filterSection={
                  <label className="productivity-toggle-row">
                    <input
                      type="checkbox"
                      data-testid="notes-show-archived-toggle"
                      checked={showArchived}
                      onChange={(e) => setShowArchived(e.target.checked)}
                    />
                    <span>Afficher les archives</span>
                  </label>
                }
                emptyStateText="Aucune note disponible"
                ariaLabel="Liste des notes"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="productivity-editor-panel" data-testid="notes-editor-panel">
                <CRTPanel
                  testId="notes-stage-crt-panel"
                  title={selectedNote ? `ÉCRAN NOTE · ${selectedNote.title || 'Untitled'}` : 'ÉCRAN NOTE · VEILLE'}
                  status={selectedNote ? (selectedNote.archived ? 'ARCHIVÉ' : 'ÉDITION ACTIVE') : 'EN ATTENTE'}
                  headerAction={
                    selectedNote && (
                      <div className="productivity-editor-actions">
                        <button
                          type="button"
                          className="btn-copper-secondary btn-sm"
                          onClick={handleSave}
                        >
                          SAVE
                        </button>
                        {selectedNote.archived ? (
                          <button
                            type="button"
                            className="btn-copper-secondary btn-sm"
                            data-testid="notes-unarchive-btn"
                            aria-label="Désarchiver la note"
                            onClick={handleArchiveToggle}
                          >
                            UNARCHIVE
                          </button>
                        ) : (
                          <button
                            type="button"
                            className="btn-copper-secondary btn-sm"
                            data-testid="notes-archive-btn"
                            aria-label="Archiver la note"
                            onClick={handleArchiveToggle}
                          >
                            ARCHIVE
                          </button>
                        )}
                      </div>
                    )
                  }
                >
                  {error && <OperationNotice testId="notes-error" message={`Opération impossible : ${error}`} onRetry={loadNotes} />}
                  {selectedNote ? (
                    <div className="industrial-module-editor-wrap">
                      <input
                        type="text"
                        className="copper-input productivity-title-input"
                        value={draftTitle}
                        onChange={(e) => setDraftTitle(e.target.value)}
                        aria-label="Titre de la note"
                      />
                      <textarea
                        className="copper-input productivity-content-input"
                        value={draftContent}
                        onChange={(e) => setDraftContent(e.target.value)}
                        aria-label="Contenu de la note"
                      />
                    </div>
                  ) : (
                    <div className="productivity-empty-state">
                      <span>Select or create a note</span>
                    </div>
                  )}
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="notes-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie des notes"
                items={[
                  {
                    id: 'notes-telemetry-total',
                    label: 'TOTAL NOTES',
                    badge: `${notes.length} ENREGISTRÉES`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>ACTIVES : {activeNotesCount}</span>
                        <span>ARCHIVÉES : {notes.length - activeNotesCount}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'notes-telemetry-stats',
                    label: 'STATISTIQUES DOCUMENT',
                    badge: 'BUFFER',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>MOTS : {wordCount}</span>
                        <span>CARACTÈRES : {charCount}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'notes-telemetry-storage',
                    label: 'STOCKAGE ISOLÉ',
                    badge: 'TRUST=0',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>SQLITE LOCAL WAL</span>
                        <span>ZÉRO FUITE RÉSEAU</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone">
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
                    : [{ label: 'ÉTAT', value: 'Aucune note sélectionnée' }]
                }
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="notes-stage-gauge"
                  label="DENSITÉ TEXTE"
                  value={Math.min(100, Math.round((charCount / 500) * 100))}
                  min={0}
                  max={100}
                  unit="%"
                  captionText={`${charCount} CAR`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
