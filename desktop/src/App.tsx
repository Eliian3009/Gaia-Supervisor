import { useState, useEffect } from 'react';
import './styles/copper-console.css';
import { HubStage } from './features/hub/HubStage';
import { ChatStage } from './features/chat/ChatStage';
import { NotesStage, ContactsStage, AgendaStage } from './features/productivity';
import { FichiersStage, SavoirStage } from './features/knowledge';
import { SystemStage } from './features/system';
import { SanteStage } from './features/sante';
import { ReseauStage } from './features/reseau';
import { ConnexionStage } from './features/connexion';
import { ImagesStage } from './features/create';
import { SkillsStage } from './features/create/SkillsStage';
import { IntegrationsStage } from './features/create/IntegrationsStage';
import { OpsStage } from './features/create/OpsStage';
import { UniversalCommandBar } from './components/copper-console/UniversalCommandBar';
import { ProviderRailSection } from './features/providers/ProviderRailSection';
import { AuditLogRailSection } from './features/audit/AuditLogRailSection';
import {
  ModuleMetadata,
  ProviderStatus,
  Conversation,
  AuditEntry,
  AppRoute,
} from './types';
import { getTauriBackend } from './services/tauri';
import { DEFAULT_LOCAL_MODEL, DEFAULT_LOCAL_PROVIDER } from './config/models';
import { NAVIGATION_ITEMS } from './config/navigation';

export type ActiveRoute = AppRoute;

export function App() {
  const backend = getTauriBackend();

  const [activeRoute, setActiveRoute] = useState<ActiveRoute>('hub');
  const [modules, setModules] = useState<ModuleMetadata[]>([]);
  const [providers, setProviders] = useState<ProviderStatus[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [auditLogs, setAuditLogs] = useState<AuditEntry[]>([]);
  const [isRightRailCollapsed, setIsRightRailCollapsed] = useState(false);
  const [shellError, setShellError] = useState<string | null>(null);

  // Load initial backend state
  const loadInitialData = async () => {
    try {
      setShellError(null);
      const [mods, provs, convs, audits] = await Promise.all([
        backend.listModules(),
        backend.listProvidersStatus(),
        backend.listConversations(),
        backend.queryAuditLogs({ limit: 20 }),
      ]);
      setModules(mods);
      setProviders(provs);
      setConversations(convs);
      setAuditLogs(audits);

      if (convs.length > 0 && !activeConversationId) {
        setActiveConversationId(convs[0].id);
      }
    } catch (err) {
      console.error('Failed to load initial backend state:', err);
      setShellError(
        err instanceof Error
          ? `Impossible de charger l’état local : ${err.message}`
          : 'Impossible de charger l’état local.'
      );
    }
  };

  useEffect(() => {
    loadInitialData();
  }, []);

  const refreshAuditLogs = async () => {
    const logs = await backend.queryAuditLogs({ limit: 20 });
    setAuditLogs(logs);
  };

  const refreshConversations = async () => {
    const convs = await backend.listConversations();
    setConversations(convs);
  };

  const refreshProviders = async () => {
    const provs = await backend.listProvidersStatus();
    setProviders(provs);
  };

  const handleCreateNewConversation = async () => {
    const title = `Conversation ${conversations.length + 1}`;
    const newConv = await backend.createConversation(
      title,
      DEFAULT_LOCAL_PROVIDER,
      DEFAULT_LOCAL_MODEL
    );
    await refreshConversations();
    setActiveConversationId(newConv.id);
    setActiveRoute('chat');
  };

  const handleDeleteConversation = async (id: string) => {
    await backend.deleteConversation(id);
    const updated = await backend.listConversations();
    setConversations(updated);
    if (activeConversationId === id) {
      setActiveConversationId(updated.length > 0 ? updated[0].id : null);
    }
  };

  const handleSetCredential = async (provider: string, apiKey: string) => {
    await backend.setProviderCredential(provider, apiKey);
    await refreshProviders();
    await refreshAuditLogs();
  };

  const handleDeleteCredential = async (provider: string) => {
    await backend.deleteProviderCredential(provider);
    await refreshProviders();
    await refreshAuditLogs();
  };

  return (
    <div className="app-container">
      {/* Top Copper Console Header */}
      <header className="copper-header">
        <div className="copper-title-badge">
          <div className="copper-badge-led" />
          <span className="copper-title">Gaia-OS Copper Console</span>
        </div>

        <div className="copper-header-center">
          <UniversalCommandBar
            onNavigate={(route) => setActiveRoute(route)}
            onNewChat={handleCreateNewConversation}
          />
        </div>

        <div className="copper-header-right">
          <div className="copper-system-status">
            <span className="status-item">
              <span className="dot dot-glow" /> TRUST=0 : ACTIVE
            </span>
            <span className="status-sep">|</span>
            <span className="status-item">
              OLLAMA : LOCAL
            </span>
          </div>

          <button
            type="button"
            className="btn-toggle-rail"
            data-testid="toggle-right-rail-btn"
            onClick={() => setIsRightRailCollapsed(!isRightRailCollapsed)}
            title={isRightRailCollapsed ? 'Expand Status Rail' : 'Collapse Status Rail'}
            aria-label={isRightRailCollapsed ? 'Expand Status Rail' : 'Collapse Status Rail'}
          >
            {isRightRailCollapsed ? '◀' : '▶'}
          </button>
        </div>
      </header>

      {shellError && (
        <div className="shell-error-banner" role="alert" data-testid="shell-error-banner">
          <span>{shellError}</span>
          <button type="button" className="btn-copper-secondary btn-xs" onClick={loadInitialData}>
            RÉESSAYER
          </button>
        </div>
      )}

      {/* 3-Zone Workspace Body */}
      <div className={`app-main ${activeRoute === 'hub' ? 'hub-active-workspace' : ''}`}>
        {/* Zone 1: Left Navigation & Context Rail (Hidden on Hub where HubStage provides the sole global navigation) */}
        {activeRoute !== 'hub' && (
          <nav
            className="nav-rail"
            data-testid="left-context-nav"
            aria-label="Module navigation"
          >
            <div className="nav-modules-group">
              {NAVIGATION_ITEMS.map((item) => (
                <button
                  key={item.route}
                  type="button"
                  className={`nav-button ${activeRoute === item.route ? 'active' : ''}`}
                  data-testid={item.testId}
                  onClick={() => setActiveRoute(item.route)}
                  aria-label={item.label}
                  aria-current={activeRoute === item.route ? 'page' : undefined}
                >
                  <span className="nav-icon" aria-hidden="true">{item.icon}</span>
                  <span>{item.label}</span>
                </button>
              ))}
            </div>

            {activeRoute === 'chat' && (
              <div className="nav-conversations-section">
                <div className="nav-section-title">
                  <span>CONVERSATIONS</span>
                  <button
                    type="button"
                    className="btn-icon-add"
                    onClick={handleCreateNewConversation}
                    title="Nouvelle conversation"
                    aria-label="Nouvelle conversation"
                  >
                    +
                  </button>
                </div>

                <div className="nav-conversations-list">
                  {conversations.map((c) => (
                    <div
                      key={c.id}
                      className={`nav-conv-item ${c.id === activeConversationId ? 'active' : ''}`}
                      onClick={() => setActiveConversationId(c.id)}
                      role="button"
                      tabIndex={0}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault();
                          setActiveConversationId(c.id);
                        }
                      }}
                      aria-pressed={c.id === activeConversationId}
                    >
                      <span className="conv-title" title={c.title}>
                        {c.title}
                      </span>
                      <button
                        type="button"
                        className="btn-conv-delete"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteConversation(c.id);
                        }}
                        title="Fermer la conversation"
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </nav>
        )}

        {/* Zone 2: Center Universal Command & Hub/Chat Stage */}
        <main
          className="stage-content"
          data-testid="center-command-stage"
        >
          {activeRoute === 'hub' && (
            <HubStage
              modules={modules}
              providers={providers}
              onSelectModule={(slug) => {
                const item = NAVIGATION_ITEMS.find((entry) => entry.route === slug);
                if (item) setActiveRoute(item.route);
              }}
              onNewChat={handleCreateNewConversation}
            />
          )}

          {activeRoute === 'chat' && (
            <ChatStage
              conversations={conversations}
              activeConversationId={activeConversationId}
              providers={providers}
              onSelectConversation={(id) => setActiveConversationId(id)}
              onNewConversation={handleCreateNewConversation}
              onDeleteConversation={handleDeleteConversation}
              onConversationUpdated={refreshConversations}
              onAuditLogUpdated={refreshAuditLogs}
              auditLogs={auditLogs}
              onSetCredential={handleSetCredential}
              onDeleteCredential={handleDeleteCredential}
            />
          )}

          {activeRoute === 'notes' && (
            <NotesStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'contacts' && (
            <ContactsStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'agenda' && (
            <AgendaStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'fichiers' && (
            <FichiersStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'savoir' && (
            <SavoirStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'system' && (
            <SystemStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'sante' && (
            <SanteStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'reseau' && (
            <ReseauStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'connexion' && (
            <ConnexionStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'images' && (
            <ImagesStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'skills' && (
            <SkillsStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'integrations' && (
            <IntegrationsStage onAuditLogUpdated={refreshAuditLogs} />
          )}

          {activeRoute === 'ops' && (
            <OpsStage onAuditLogUpdated={refreshAuditLogs} />
          )}
        </main>

        {/* Zone 3: Right Provider Status & Security Audit Rail (Hidden on Hub and Chat where right status is natively integrated) */}
        {activeRoute !== 'hub' && activeRoute !== 'chat' && (
          <aside
            className={`right-status-rail ${isRightRailCollapsed ? 'collapsed' : ''}`}
            data-testid="right-status-rail"
            aria-label="Rail d'état des fournisseurs et audit"
          >
            <div className="rail-content-wrap">
              <ProviderRailSection
                providers={providers}
                onSetCredential={handleSetCredential}
                onDeleteCredential={handleDeleteCredential}
              />

              <AuditLogRailSection
                entries={auditLogs}
                onRefresh={refreshAuditLogs}
              />
            </div>
          </aside>
        )}
      </div>
    </div>
  );
}

export default App;
