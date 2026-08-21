import { useCallback, useEffect, useState } from 'react';
import { SearchResult, Workspace } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { KnowledgeMetadataRail } from './KnowledgeMetadataRail';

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

  const selectedResult = results.find((r) => r.file_id === selectedResultId) ?? null;

  const loadWorkspaces = useCallback(async () => {
    const items = await backend.listWorkspaces();
    setWorkspaces(items);
  }, [backend]);

  useEffect(() => {
    loadWorkspaces();
  }, [loadWorkspaces]);

  const handleSearch = async () => {
    const query = searchQuery.trim();
    if (!query) return;
    const hits = await backend.searchKnowledge(
      query,
      filterWorkspaceId || null
    );
    setResults(hits);
    setHasSearched(true);
    setSelectedResultId(hits[0]?.file_id ?? null);
    await onAuditLogUpdated?.();
  };

  const displayName = (ws: Workspace) => ws.label || ws.root_path;

  return (
    <div className="knowledge-stage" data-testid="savoir-stage">
      <aside className="knowledge-list-panel" data-testid="savoir-filter-panel">
        <div className="knowledge-panel-header">
          <span className="knowledge-panel-title">SOURCES</span>
        </div>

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

        <div className="knowledge-filter-section">
          <span className="knowledge-rail-section-label">LOCAL ONLY</span>
          <p className="knowledge-audit-note text-dim">
            Search runs over locally indexed files. No cloud or network queries.
          </p>
        </div>
      </aside>

      <section className="knowledge-center-panel" data-testid="savoir-results-panel">
        <div className="knowledge-search-bar">
          <input
            type="search"
            className="copper-input knowledge-search-input"
            data-testid="savoir-search-input"
            placeholder="Search indexed knowledge..."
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
            <li className="knowledge-empty-state inline">No matches in local index.</li>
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
      </section>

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
            : [{ label: 'STATUS', value: hasSearched ? 'No result selected' : 'Awaiting search' }]
        }
      />
    </div>
  );
}
