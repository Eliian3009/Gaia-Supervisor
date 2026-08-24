import { useCallback, useEffect, useState } from 'react';
import { IndexedFile, IndexSummary, Workspace } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { KnowledgeMetadataRail } from './KnowledgeMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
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
  const [workspacePath, setWorkspacePath] = useState('');
  const [workspaceLabel, setWorkspaceLabel] = useState('');
  const [isIndexing, setIsIndexing] = useState(false);

  const selectedWorkspace = workspaces.find((w) => w.id === selectedWorkspaceId) ?? null;
  const selectedFile = indexedFiles.find((f) => f.id === selectedFileId) ?? null;

  const loadWorkspaces = useCallback(async () => {
    const items = await backend.listWorkspaces();
    setWorkspaces(items);
    if (selectedWorkspaceId && !items.find((w) => w.id === selectedWorkspaceId)) {
      setSelectedWorkspaceId(items[0]?.id ?? null);
    }
  }, [backend, selectedWorkspaceId]);

  const loadIndexedFiles = useCallback(async () => {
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
    const created = await backend.registerWorkspace(path, workspaceLabel.trim() || null);
    setWorkspacePath('');
    setWorkspaceLabel('');
    await loadWorkspaces();
    setSelectedWorkspaceId(created.id);
    await onAuditLogUpdated?.();
  };

  const handleIndexWorkspace = async () => {
    if (!selectedWorkspaceId) return;
    setIsIndexing(true);
    try {
      const summary = await backend.indexWorkspace(selectedWorkspaceId);
      setIndexSummary(summary);
      await loadIndexedFiles();
      await onAuditLogUpdated?.();
    } finally {
      setIsIndexing(false);
    }
  };

  const displayName = (ws: Workspace) => ws.label || ws.root_path;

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
                      REGISTER WORKSPACE
                    </button>
                  </div>
                }
                emptyStateText="No workspaces registered"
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
                        {isIndexing ? 'INDEXING…' : 'INDEX WORKSPACE'}
                      </button>
                    </div>
                  }
                >
                  <div className="industrial-module-editor-wrap">
                    {selectedWorkspace ? (
                      <ul className="knowledge-item-list indexed-files">
                        {indexedFiles.length === 0 ? (
                          <li className="knowledge-empty-state inline">No indexed files yet — run index.</li>
                        ) : (
                          indexedFiles.map((file) => (
                            <li key={file.id}>
                              <button
                                type="button"
                                className={`knowledge-list-item ${file.id === selectedFileId ? 'active' : ''}`}
                                onClick={() => setSelectedFileId(file.id)}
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
                        <span>Register and select a local workspace</span>
                      </div>
                    )}
                  </div>
                </CRTPanel>
              </section>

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
                title="INDEX STATUS"
                statusLabel={indexSummary ? 'INDEXED' : selectedWorkspace ? 'REGISTERED' : 'IDLE'}
                statusVariant={indexSummary ? 'indexed' : selectedWorkspace ? 'active' : 'idle'}
                fields={
                  selectedWorkspace
                    ? [
                        { label: 'ROOT', value: selectedWorkspace.root_path },
                        { label: 'REGISTERED', value: selectedWorkspace.registered_at },
                        ...(indexSummary
                          ? [
                              {
                                label: 'FILES INDEXED',
                                value: String(indexSummary.files_indexed),
                              },
                              {
                                label: 'FILES SKIPPED',
                                value: String(indexSummary.files_skipped),
                              },
                              {
                                label: 'BYTES INDEXED',
                                value: String(indexSummary.bytes_indexed),
                              },
                            ]
                          : [{ label: 'STATUS', value: 'Awaiting index run' }]),
                        ...(selectedFile
                          ? [
                              { label: 'SELECTED FILE', value: selectedFile.file_name },
                              { label: 'PATH', value: selectedFile.relative_path },
                              { label: 'SIZE', value: `${selectedFile.size_bytes} bytes` },
                            ]
                          : []),
                      ]
                    : [{ label: 'STATUS', value: 'No workspace selected' }]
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
