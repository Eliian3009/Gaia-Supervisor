import { useCallback, useEffect, useState } from 'react';
import { SearchResult, Workspace } from '../../types';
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

export interface SavoirStageProps {
  onAuditLogUpdated?: () => void;
}

export function SavoirStage({ onAuditLogUpdated }: SavoirStageProps) {
  const backend = getTauriBackend();
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [filterWorkspaceId, setFilterWorkspaceId] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [selectedResultId, setSelectedResultId] = useState<string | null>(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectedResult = results.find((r) => r.file_id === selectedResultId) ?? null;

  const loadWorkspaces = useCallback(async () => {
    try {
      setError(null);
      const items = await backend.listWorkspaces();
      setWorkspaces(items);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, [backend]);

  useEffect(() => {
    loadWorkspaces();
  }, [loadWorkspaces]);

  const handleSearch = async () => {
    const query = searchQuery.trim();
    if (!query) return;
    try {
      setError(null);
      const hits = await backend.searchKnowledge(
        query,
        filterWorkspaceId || null
      );
      setResults(hits);
      setHasSearched(true);
      setSelectedResultId(hits[0]?.file_id ?? null);
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const displayName = (ws: Workspace) => ws.label || ws.root_path;

  const controlRailItems = [
    {
      id: 'all-workspaces',
      index: '00',
      icon: '🌐',
      label: 'TOUS LES WORKSPACES',
      status: 'GLOBAL',
      active: filterWorkspaceId === '',
      onClick: () => setFilterWorkspaceId(''),
    },
    ...workspaces.map((ws, index) => ({
      id: ws.id,
      index: String(index + 1).padStart(2, '0'),
      icon: '📁',
      label: displayName(ws),
      status: 'SOURCE',
      active: filterWorkspaceId === ws.id,
      onClick: () => setFilterWorkspaceId(ws.id),
    })),
  ];

  const topRank = results.length > 0 ? results[0].rank : 0;

  return (
    <div className="knowledge-stage" data-testid="savoir-stage">
      <IndustrialFrame
        testId="savoir-stage-frame"
        title="GAIA-OS · MOTEUR DE SAVOIR & RECHERCHE LOCALE"
        subtitle="RECHERCHE FULL-TEXT LOCALE FTS · AUCUN APPEL EXTERNE · TRUST=0"
        serialBadge="KNOW-SYS // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Savoir"
      >
        <ModuleCockpitLayout
          testId="savoir-stage-cockpit"
          leftRail={
            <aside className="knowledge-list-panel" data-testid="savoir-filter-panel">
              <ControlRail
                testId="savoir-stage-control-rail"
                title="SOURCES & FILTRES"
                items={controlRailItems}
                headerAction={null}
                filterSection={
                  <div className="knowledge-filter-section">
                    <label className="knowledge-filter-label" htmlFor="savoir-workspace-filter">
                      Workspace filter
                    </label>
                    <select
                      id="savoir-workspace-filter"
                      className="copper-input"
                      data-testid="savoir-workspace-filter"
                      value={filterWorkspaceId}
                      onChange={(e) => setFilterWorkspaceId(e.target.value)}
                    >
                      <option value="">All registered workspaces</option>
                      {workspaces.map((ws) => (
                        <option key={ws.id} value={ws.id}>
                          {displayName(ws)}
                        </option>
                      ))}
                    </select>
                  </div>
                }
                emptyStateText="Aucune source disponible"
                ariaLabel="Filtres de sources de savoir"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="knowledge-center-panel" data-testid="savoir-results-panel">
                <CRTPanel
                  testId="savoir-stage-crt-panel"
                  title={hasSearched ? `RÉSULTATS DE RECHERCHE (${results.length} OCCURRENCES)` : 'RECHERCHE DE CONNAISSANCES'}
                  status={hasSearched ? (results.length > 0 ? 'CORRESPONDANCES TROUVÉES' : 'AUCUN RÉSULTAT') : 'PRÊT POUR RECHERCHE'}
                  headerAction={null}
                >
                  {error && (
                    <OperationNotice
                      testId="savoir-error"
                      message={`Recherche impossible : ${error}`}
                      onRetry={handleSearch}
                    />
                  )}
                  <div className="industrial-module-editor-wrap">
                    <div className="knowledge-search-bar">
                      <input
                        type="search"
                        className="copper-input knowledge-search-input"
                        data-testid="savoir-search-input"
                        placeholder="Rechercher dans le savoir indexé…"
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') {
                            e.preventDefault();
                            handleSearch();
                          }
                        }}
                        aria-label="Knowledge search query"
                      />
                      <button
                        type="button"
                        className="btn-copper-primary btn-sm"
                        data-testid="savoir-search-btn"
                        onClick={handleSearch}
                      >
                        SEARCH
                      </button>
                    </div>

                    <ul className="knowledge-item-list search-results" data-testid="savoir-results-list">
                      {!hasSearched ? (
                        <li className="knowledge-empty-state inline">Enter a query to search local index.</li>
                      ) : results.length === 0 ? (
                        <li className="knowledge-empty-state inline">Aucun résultat dans l’index local.</li>
                      ) : (
                        results.map((result) => (
                          <li key={`${result.workspace_id}-${result.file_id}`}>
                            <button
                              type="button"
                              className={`knowledge-result-item ${result.file_id === selectedResultId ? 'active' : ''}`}
                              onClick={() => setSelectedResultId(result.file_id)}
                            >
                              <span className="result-file-name">{result.file_name}</span>
                              <span className="result-path">{result.relative_path}</span>
                              <span className="result-snippet">{result.snippet}</span>
                            </button>
                          </li>
                        ))
                      )}
                    </ul>
                  </div>
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="savoir-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie de recherche savoir"
                items={[
                  {
                    id: 'savoir-telemetry-hits',
                    label: 'RÉSULTATS TROUVÉS',
                    badge: `${results.length} HITS`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>OCCURRENCES : {results.length}</span>
                        <span>FILTRE : {filterWorkspaceId ? 'CIBLÉ' : 'GLOBAL'}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'savoir-telemetry-rank',
                    label: 'PERTINENCE MAX',
                    badge: 'BM25 / FTS',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>SCORE : {topRank > 0 ? topRank.toFixed(2) : '0.00'}</span>
                        <span>INDEX : SQLITE FTS5</span>
                      </div>
                    ),
                  },
                  {
                    id: 'savoir-telemetry-privacy',
                    label: 'CONFIDENTIALITÉ REQUÊTE',
                    badge: 'TRUST=0',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>RECHERCHE 100% LOCALE</span>
                        <span>ZÉRO FUITE PROMPT</span>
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
                testId="savoir-source-rail"
                title="SOURCE INSPECTOR"
                statusLabel={selectedResult ? 'MATCH' : hasSearched ? 'NO MATCH' : 'READY'}
                statusVariant={selectedResult ? 'indexed' : 'idle'}
                fields={
                  selectedResult
                    ? [
                        { label: 'FILE', value: selectedResult.file_name },
                        { label: 'PATH', value: selectedResult.relative_path },
                        { label: 'WORKSPACE', value: selectedResult.workspace_id },
                        { label: 'RANK', value: selectedResult.rank.toFixed(2) },
                        { label: 'SNIPPET', value: selectedResult.snippet },
                      ]
                    : [{ label: 'ÉTAT', value: hasSearched ? 'Aucun résultat sélectionné' : 'En attente de recherche' }]
                }
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="savoir-stage-gauge"
                  label="PERTINENCE"
                  value={Math.min(100, Math.round(topRank * 10))}
                  min={0}
                  max={100}
                  unit="%"
                  captionText={`${results.length} RÉSULTATS`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
