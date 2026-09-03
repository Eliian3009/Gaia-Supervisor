import { useCallback, useEffect, useState } from 'react';
import { IndexedFile, IndexSummary, Workspace } from '../../types';
import { IndexedFileContent } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { KnowledgeMetadataRail } from './KnowledgeMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
  OperationNotice,
} from '../../components/industrial';

export interface FichiersStageProps {
  onAuditLogUpdated?: () => void;
}

export function FichiersStage({ onAuditLogUpdated }: FichiersStageProps) {
  const backend = getTauriBackend();
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [selectedWorkspaceId, setSelectedWorkspaceId] = useState<string | null>(null);
  const [indexedFiles, setIndexedFiles] = useState<IndexedFile[]>([]);
  const [indexSummary, setIndexSummary] = useState<IndexSummary | null>(null);
  const [selectedFileId, setSelectedFileId] = useState<string | null>(null);
  const [selectedFileContent, setSelectedFileContent] = useState<IndexedFileContent | null>(null);
  const [workspacePath, setWorkspacePath] = useState('');
  const [workspaceLabel, setWorkspaceLabel] = useState('');
  const [isIndexing, setIsIndexing] = useState(false);
  const [isReindexing, setIsReindexing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectedWorkspace = workspaces.find((w) => w.id === selectedWorkspaceId) ?? null;
  const selectedFile = indexedFiles.find((f) => f.id === selectedFileId) ?? null;

  const loadWorkspaces = useCallback(async () => {
    try {
      setError(null);
      const items = await backend.listWorkspaces();
      setWorkspaces(items);
      if (selectedWorkspaceId && !items.find((w) => w.id === selectedWorkspaceId)) {
        setSelectedWorkspaceId(items[0]?.id ?? null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, [backend, selectedWorkspaceId]);

  const loadIndexedFiles = useCallback(async () => {
    try {
      setError(null);
      if (!selectedWorkspaceId) {
        setIndexedFiles([]);
        setIndexSummary(null);
        return;
      }
      const files = await backend.listIndexedFiles(selectedWorkspaceId);
      setIndexedFiles(files);
      if (files.length > 0) {
        setIndexSummary({
          workspace_id: selectedWorkspaceId,
          files_indexed: files.length,
          files_skipped: 0,
          bytes_indexed: files.reduce((sum, f) => sum + f.size_bytes, 0),
        });
      } else {
        setIndexSummary(null);
      }
      if (selectedFileId && !files.find((f) => f.id === selectedFileId)) {
        setSelectedFileId(files[0]?.id ?? null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, [backend, selectedWorkspaceId, selectedFileId]);

  useEffect(() => {
    loadWorkspaces();
  }, [loadWorkspaces]);

  useEffect(() => {
    loadIndexedFiles();
  }, [loadIndexedFiles]);

  const handleRegisterWorkspace = async () => {
    const path = workspacePath.trim();
    if (!path) return;
    try {
      setError(null);
      const created = await backend.registerWorkspace(path, workspaceLabel.trim() || null);
      setWorkspacePath('');
      setWorkspaceLabel('');
      await loadWorkspaces();
      setSelectedWorkspaceId(created.id);
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleIndexWorkspace = async () => {
    if (!selectedWorkspaceId) return;
    setIsIndexing(true);
    setError(null);
    try {
      const summary = await backend.indexWorkspace(selectedWorkspaceId);
      setIndexSummary(summary);
      await loadIndexedFiles();
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsIndexing(false);
    }
  };

  const displayName = (ws: Workspace) => ws.label || ws.root_path;

  const handleSelectFile = async (file: IndexedFile) => {
    setSelectedFileId(file.id);
    setError(null);
    if (!selectedWorkspaceId) return;
    try {
      const content = await backend.getIndexedFile(selectedWorkspaceId, file.id);
      setSelectedFileContent(content);
      if (content) {
        await onAuditLogUpdated?.();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleReindexFile = async () => {
    if (!selectedWorkspaceId || !selectedFile) return;
    setIsReindexing(true);
    setError(null);
    try {
      const content = await backend.indexWorkspaceFile(selectedWorkspaceId, selectedFile.relative_path);
      setSelectedFileContent(content);
      await loadIndexedFiles();
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsReindexing(false);
    }
  };

  const controlRailItems = workspaces.map((ws, index) => ({
    id: ws.id,
    index: String(index + 1).padStart(2, '0'),
    icon: '📁',
    label: displayName(ws),
    status: ws.id === selectedWorkspaceId ? 'SÉLECTIONNÉ' : 'ENREGISTRÉ',
    active: ws.id === selectedWorkspaceId,
    onClick: () => setSelectedWorkspaceId(ws.id),
  }));

  const totalBytes = indexSummary ? indexSummary.bytes_indexed : 0;
  const totalFiles = indexedFiles.length;

  return (
    <div className="knowledge-stage" data-testid="fichiers-stage">
      <IndustrialFrame
        testId="fichiers-stage-frame"
        title="GAIA-OS · GESTIONNAIRE FICHIERS & WORKSPACES"
        subtitle="INDEXATION LOCALE STRICTE · CONFINEMENT CANONIQUE · ZÉRO TRANSMISSION"
        serialBadge="FILE-SYS // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Fichiers"
      >
        <ModuleCockpitLayout
          testId="fichiers-stage-cockpit"
          leftRail={
            <aside className="knowledge-list-panel" data-testid="fichiers-workspace-panel">
              <ControlRail
                testId="fichiers-stage-control-rail"
                title="REGISTRE WORKSPACES"
                items={controlRailItems}
                headerAction={null}
                filterSection={
                  <div className="knowledge-register-form">
                    <input
                      type="text"
                      className="copper-input"
                      data-testid="fichiers-workspace-path-input"
                      placeholder="Absolute workspace path..."
                      value={workspacePath}
                      onChange={(e) => setWorkspacePath(e.target.value)}
                      aria-label="Workspace root path"
                    />
                    <input
                      type="text"
                      className="copper-input"
                      placeholder="Label (optional)"
                      value={workspaceLabel}
                      onChange={(e) => setWorkspaceLabel(e.target.value)}
                      aria-label="Workspace label"
                    />
                    <button
                      type="button"
                      className="btn-copper-primary btn-sm"
                      data-testid="fichiers-register-workspace-btn"
                      onClick={handleRegisterWorkspace}
                    >
                      ENREGISTRER L’ESPACE
                    </button>
                  </div>
                }
                emptyStateText="Aucun espace de travail enregistré"
                ariaLabel="Liste des workspaces"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="knowledge-center-panel" data-testid="fichiers-file-list-panel">
                <CRTPanel
                  testId="fichiers-stage-crt-panel"
                  title={selectedWorkspace ? `EXPLORATEUR · ${displayName(selectedWorkspace)}` : 'EXPLORATEUR FICHIERS · VEILLE'}
                  status={isIndexing ? 'INDEXATION EN COURS…' : indexSummary ? 'INDEX À JOUR' : selectedWorkspace ? 'PRÊT POUR INDEX' : 'ATTENTE RACINE'}
                  headerAction={
                    <div className="knowledge-editor-actions">
                      <button
                        type="button"
                        className="btn-copper-secondary btn-sm"
                        data-testid="fichiers-index-btn"
                        disabled={!selectedWorkspaceId || isIndexing}
                        onClick={handleIndexWorkspace}
                      >
                        {isIndexing ? 'INDEXATION…' : 'INDEXER L’ESPACE'}
                      </button>
                    </div>
                  }
                >
                  {error && (
                    <OperationNotice
                      testId="fichiers-error"
                      message={`Opération impossible : ${error}`}
                      onRetry={loadWorkspaces}
                    />
                  )}
                  <div className="industrial-module-editor-wrap">
                    {selectedWorkspace ? (
                      <ul className="knowledge-item-list indexed-files">
                        {indexedFiles.length === 0 ? (
                          <li className="knowledge-empty-state inline">Aucun fichier indexé — lance une indexation.</li>
                        ) : (
                          indexedFiles.map((file) => (
                            <li key={file.id}>
                              <button
                                type="button"
                                className={`knowledge-list-item ${file.id === selectedFileId ? 'active' : ''}`}
                                onClick={() => handleSelectFile(file)}
                              >
                                <span className="item-title">{file.relative_path}</span>
                                <span className="item-meta">{file.size_bytes} B</span>
                              </button>
                            </li>
                          ))
                        )}
                      </ul>
                    ) : (
                      <div className="knowledge-empty-state">
                        <span>Enregistre puis sélectionne un espace de travail local.</span>
                      </div>
                    )}
                  </div>
                </CRTPanel>
              </section>

              {/* File preview */}
              {selectedWorkspace && (
                <section className="knowledge-preview-panel" data-testid="fichiers-file-preview">
                  <div className="knowledge-preview-header">
                    <span className="knowledge-preview-title">
                      {selectedFile ? `APERÇU · ${selectedFile.file_name}` : 'APERÇU FICHIER'}
                    </span>
                    <button
                      type="button"
                      className="btn-copper-secondary btn-sm"
                      data-testid="fichiers-reindex-file-btn"
                      disabled={!selectedFile || isReindexing}
                      onClick={handleReindexFile}
                    >
                      {isReindexing ? 'REINDEXATION…' : 'RÉINDEXER LE FICHIER'}
                    </button>
                  </div>
                  <pre className="knowledge-preview-content mono">
                    {selectedFileContent ? selectedFileContent.content : 'Sélectionne un fichier indexé pour afficher son contenu local.'}
                  </pre>
                </section>
              )}

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="fichiers-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie des fichiers"
                items={[
                  {
                    id: 'fichiers-telemetry-count',
                    label: 'FICHIERS INDEXÉS',
                    badge: `${totalFiles} FICHIERS`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>TOTAL : {totalFiles}</span>
                        <span>SKIPPED : {indexSummary ? indexSummary.files_skipped : 0}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'fichiers-telemetry-bytes',
                    label: 'VOLUME DONNÉES',
                    badge: 'OCTETS',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>VOLUME : {totalBytes} B</span>
                        <span>MAX FICHIER : 1 MiB</span>
                      </div>
                    ),
                  },
                  {
                    id: 'fichiers-telemetry-isolation',
                    label: 'ISOLATION RACINE',
                    badge: 'TRUST=0',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>REFUS TRAVERSAL ..</span>
                        <span>SYMLINKS CONFINÉS</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone">
              <KnowledgeMetadataRail
                testId="fichiers-index-rail"
                title="ÉTAT DE L’INDEX"
                statusLabel={indexSummary ? 'INDEXÉ' : selectedWorkspace ? 'ENREGISTRÉ' : 'VEILLE'}
                statusVariant={indexSummary ? 'indexed' : selectedWorkspace ? 'active' : 'idle'}
                fields={
                  selectedWorkspace
                    ? [
                        { label: 'ROOT', value: selectedWorkspace.root_path },
                        { label: 'REGISTERED', value: selectedWorkspace.registered_at },
                        ...(indexSummary
                          ? [
                              {
                                label: 'FICHIERS INDEXÉS',
                                value: String(indexSummary.files_indexed),
                              },
                              {
                                label: 'FICHIERS IGNORÉS',
                                value: String(indexSummary.files_skipped),
                              },
                              {
                                label: 'OCTETS INDEXÉS',
                                value: String(indexSummary.bytes_indexed),
                              },
                            ]
                          : [{ label: 'ÉTAT', value: 'En attente d’indexation' }]),
                        ...(selectedFile
                          ? [
                              { label: 'FICHIER SÉLECTIONNÉ', value: selectedFile.file_name },
                              { label: 'CHEMIN', value: selectedFile.relative_path },
                              { label: 'TAILLE', value: `${selectedFile.size_bytes} octets` },
                            ]
                          : []),
                      ]
                    : [{ label: 'ÉTAT', value: 'Aucun espace sélectionné' }]
                }
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="fichiers-stage-gauge"
                  label="CAPACITÉ INDEX"
                  value={Math.min(100, Math.round((totalBytes / (1024 * 1024)) * 100))}
                  min={0}
                  max={100}
                  unit="%"
                  captionText={`${totalFiles} FICHIERS`}
                />
              </div>
            </div>
          }
        />

        {indexSummary && (
          <span className="sr-only" data-testid="fichiers-index-status">
            {indexSummary.files_indexed} files indexed
          </span>
        )}
      </IndustrialFrame>
    </div>
  );
}
