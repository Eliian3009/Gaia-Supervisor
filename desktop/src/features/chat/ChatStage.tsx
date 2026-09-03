import React, { useState, useEffect, useRef } from 'react';
import {
  Conversation,
  ChatMessage,
  ProviderStatus,
  ConfirmationDraft,
  ChatStreamEvent,
  AuditEntry,
} from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { DEFAULT_LOCAL_MODEL } from '../../config/models';
import { sha256Hex } from '../../utils/crypto';
import { Trust0ConfirmationModal } from '../../components/copper-console/Trust0ConfirmationModal';
import { ProviderRailSection } from '../providers/ProviderRailSection';
import { AuditLogRailSection } from '../audit/AuditLogRailSection';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
} from '../../components/industrial';

export interface ChatStageProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  providers: ProviderStatus[];
  onSelectConversation?: (id: string) => void;
  onNewConversation: () => void;
  onDeleteConversation?: (id: string) => void;
  onConversationUpdated?: () => void;
  onAuditLogUpdated?: () => void;
  auditLogs?: AuditEntry[];
  onSetCredential?: (provider: string, apiKey: string) => Promise<void>;
  onDeleteCredential?: (provider: string) => Promise<void>;
}

export function ChatStage({
  conversations,
  activeConversationId,
  providers,
  onSelectConversation,
  onNewConversation,
  onDeleteConversation,
  onConversationUpdated,
  onAuditLogUpdated,
  auditLogs = [],
  onSetCredential,
  onDeleteCredential,
}: ChatStageProps) {
  const backend = getTauriBackend();

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputText, setInputText] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamDelta, setStreamDelta] = useState('');
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Trust=0 Confirmation state
  const [pendingDraft, setPendingDraft] = useState<ConfirmationDraft | null>(null);
  const [pendingPrompt, setPendingPrompt] = useState<string>('');
  const [isConfirming, setIsConfirming] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const currentConversation = conversations.find((c) => c.id === activeConversationId);

  // Load messages when conversation changes
  useEffect(() => {
    if (!activeConversationId) {
      setMessages([]);
      return;
    }

    let isMounted = true;
    backend.listMessages(activeConversationId).then((msgs) => {
      if (isMounted) {
        setMessages(msgs);
        setStreamDelta('');
        setIsStreaming(false);
      }
    });

    // Listen to real-time stream events
    let unlisten: (() => void) | undefined;
    backend
      .listenChatStream(activeConversationId, (event: ChatStreamEvent) => {
        if (!isMounted) return;

        if (event.type === 'start') {
          setIsStreaming(true);
          setStreamDelta('');
          setErrorMessage(null);
        } else if (event.type === 'delta') {
          setStreamDelta((prev) => prev + event.payload.delta);
        } else if (event.type === 'done') {
          setIsStreaming(false);
          setStreamDelta('');
          // Refresh messages from db
          backend.listMessages(activeConversationId).then((refreshed) => {
            if (isMounted) setMessages(refreshed);
          });
          onAuditLogUpdated?.();
        } else if (event.type === 'error') {
          setIsStreaming(false);
          setErrorMessage(event.payload.error);
          onAuditLogUpdated?.();
        } else if (event.type === 'cancelled') {
          setIsStreaming(false);
          setStreamDelta('');
          onAuditLogUpdated?.();
        }
      })
      .then((fn) => {
        unlisten = fn;
      });

    return () => {
      isMounted = false;
      if (unlisten) unlisten();
    };
  }, [activeConversationId]);

  // Scroll to bottom on new messages or deltas
  useEffect(() => {
    if (typeof messagesEndRef.current?.scrollIntoView === 'function') {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, streamDelta]);

  // Handle provider & model change
  const handleProviderChange = async (newProvider: string) => {
    if (!activeConversationId || !currentConversation) return;
    const defaultModel =
      newProvider === 'ollama'
        ? DEFAULT_LOCAL_MODEL
        : newProvider === 'openrouter'
        ? 'anthropic/claude-3-haiku'
        : 'gpt-4o';

    await backend.updateConversationProviderAndModel(
      activeConversationId,
      newProvider,
      defaultModel
    );
    onConversationUpdated?.();
    onAuditLogUpdated?.();
  };

  const handleModelChange = async (newModel: string) => {
    if (!activeConversationId || !currentConversation) return;
    await backend.updateConversationProviderAndModel(
      activeConversationId,
      currentConversation.provider,
      newModel
    );
    onConversationUpdated?.();
  };

  // Send message flow with Trust=0 checks
  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const prompt = inputText.trim();
    if (!prompt || !activeConversationId || !currentConversation || isStreaming) return;

    setErrorMessage(null);
    const isCloudProvider = currentConversation.provider !== 'ollama';

    if (isCloudProvider) {
      // Must request confirmation draft from Rust authority
      try {
        const digest = await sha256Hex(prompt);
        const draft = await backend.requestConfirmationDraft({
          conversation_id: activeConversationId,
          provider: currentConversation.provider,
          message_digest: digest,
          description: `Message Cloud (${prompt.length} car)`,
        });

        setPendingDraft(draft);
        setPendingPrompt(prompt);
        onAuditLogUpdated?.();
      } catch (err) {
        setErrorMessage(`Échec émission jeton Trust=0 : ${err}`);
      }
      return;
    }

    // Local Ollama flow: send directly
    setInputText('');
    try {
      await backend.sendChatMessage({
        conversation_id: activeConversationId,
        content: prompt,
        confirmation_token: null,
      });
      onAuditLogUpdated?.();
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : String(err));
    }
  };

  // Confirm cloud draft
  const handleConfirmDraft = async () => {
    if (!pendingDraft || !activeConversationId) return;
    setIsConfirming(true);
    try {
      const confirmed = await backend.confirmDraft({
        token: pendingDraft.token,
        conversation_id: pendingDraft.conversation_id,
        provider: pendingDraft.provider,
        message_digest: pendingDraft.message_digest,
        confirmed: true,
      });

      if (!confirmed) {
        throw new Error('La confirmation a été refusée');
      }

      const promptToSend = pendingPrompt;
      setPendingDraft(null);
      setPendingPrompt('');
      setInputText('');

      await backend.sendChatMessage({
        conversation_id: activeConversationId,
        content: promptToSend,
        confirmation_token: confirmed.token,
      });
      onAuditLogUpdated?.();
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : String(err));
      setPendingDraft(null);
      setPendingPrompt('');
    } finally {
      setIsConfirming(false);
    }
  };

  // Deny cloud draft
  const handleDenyDraft = async () => {
    if (!pendingDraft) return;
    try {
      await backend.confirmDraft({
        token: pendingDraft.token,
        conversation_id: pendingDraft.conversation_id,
        provider: pendingDraft.provider,
        message_digest: pendingDraft.message_digest,
        confirmed: false,
      });
      onAuditLogUpdated?.();
    } catch (err) {
      console.error('Erreur refus jeton', err);
    } finally {
      setPendingDraft(null);
      setPendingPrompt('');
    }
  };

  const handleCancelStream = async () => {
    if (!activeConversationId) return;
    await backend.cancelChatStream(activeConversationId);
    setIsStreaming(false);
    setStreamDelta('');
  };

  // Build items for ControlRail from conversations list
  const conversationRailItems = conversations.map((conv, index) => ({
    id: conv.id,
    index: String(index + 1).padStart(2, '0'),
    icon: '💬',
    label: conv.title || 'Conversation',
    status: conv.provider === 'ollama' ? 'LOCAL' : 'CLOUD',
    active: conv.id === activeConversationId,
    onClick: () => onSelectConversation?.(conv.id),
  }));

  const totalTokensEstimated = messages.reduce((acc, m) => acc + Math.round(m.content.length / 4), 0);

  return (
    <div data-testid="chat-stage" className="chat-stage-wrapper">
      <IndustrialFrame
        testId="chat-stage-frame"
        title="GAIA-OS · MODULE DIALOGUE INDUSTRIEL"
        subtitle="DIALOGUE IA LOCAL & CLOUD SÉCURISÉ · TRUST=0 STRICT"
        serialBadge="CHAT-SYS // LLM-ROUTER"
        statusText={currentConversation?.provider === 'ollama' ? 'LOCAL SÉCURISÉ' : 'CLOUD CONFIRMÉ'}
        ariaLabel="Console Industrielle Dialogue IA"
      >
        <ModuleCockpitLayout
          testId="chat-stage-cockpit"
          leftRail={
            <aside className="chat-conversations-panel" data-testid="chat-conversations-panel">
              <ControlRail
                testId="chat-stage-control-rail"
                title="CONVERSATIONS"
                items={conversationRailItems}
                headerAction={
                  <button
                    type="button"
                    className="btn-copper-primary btn-sm"
                    data-testid="new-conversation-btn"
                    onClick={onNewConversation}
                    aria-label="Nouvelle conversation"
                  >
                    + NOUVEAU
                  </button>
                }
                emptyStateText="Aucune conversation active"
                ariaLabel="Liste des conversations"
                footerAction={
                  activeConversationId && onDeleteConversation ? (
                    <button
                      type="button"
                      className="btn-copper-danger btn-sm full-width-action"
                      onClick={() => onDeleteConversation(activeConversationId)}
                      aria-label="Fermer la conversation active"
                    >
                      FERMER SESSION
                    </button>
                  ) : null
                }
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="chat-main-terminal-panel" data-testid="chat-terminal-panel">
                <CRTPanel
                  testId="chat-stage-crt-panel"
                  title={currentConversation ? `TERMINAL IA · ${currentConversation.title}` : 'TERMINAL IA · VEILLE'}
                  status={isStreaming ? 'RÉPONSE EN FLUX...' : (currentConversation?.provider === 'ollama' ? 'LOCAL (OLLAMA)' : 'FOURNISSEUR DISTANT (TRUST=0)')}
                  headerAction={
                    <div className="chat-provider-controls">
                      <label className="control-label" htmlFor="provider-select">FOURNISSEUR :</label>
                      <select
                        id="provider-select"
                        data-testid="provider-select"
                        className="copper-select"
                        value={currentConversation?.provider || 'ollama'}
                        onChange={(e) => handleProviderChange(e.target.value)}
                        disabled={!activeConversationId || isStreaming}
                        aria-label="Sélectionner le fournisseur"
                      >
                        {providers.map((p) => (
                          <option key={p.id} value={p.id}>
                            {p.name} {p.requires_confirmation ? '(Trust=0 Cloud)' : '(Local)'}
                          </option>
                        ))}
                      </select>

                      <label className="control-label" htmlFor="model-select">MODÈLE :</label>
                      <input
                        id="model-select"
                        type="text"
                        data-testid="model-input"
                        className="copper-input-sm"
                        value={currentConversation?.model || DEFAULT_LOCAL_MODEL}
                        onChange={(e) => handleModelChange(e.target.value)}
                        disabled={!activeConversationId || isStreaming}
                        aria-label="Nom du modèle"
                      />
                    </div>
                  }
                >
                  {errorMessage && (
                    <div className="chat-error-banner" role="alert">
                      <span>⚠️ {errorMessage}</span>
                      <button type="button" className="btn-close-sm" onClick={() => setErrorMessage(null)}>✕</button>
                    </div>
                  )}

                  {/* Messages Scroll Area */}
                  <div className="chat-messages-container" data-testid="chat-messages-container">
                    {messages.length === 0 && !isStreaming ? (
                      <div className="chat-empty-state">
                        <div className="empty-icon">💬</div>
                        <h3>Aucun message pour le moment</h3>
                        <p>
                          Saisissez un message pour démarrer la session avec{' '}
                          <strong>{currentConversation?.provider || 'Ollama (Local)'}</strong>.
                        </p>
                      </div>
                    ) : (
                      messages.map((msg) => (
                        <div
                          key={msg.id}
                          className={`chat-bubble-wrap ${msg.role === 'user' ? 'bubble-user' : 'bubble-assistant'}`}
                          data-testid={`message-${msg.id}`}
                        >
                          <div className="bubble-header">
                            <span className="bubble-role">{msg.role === 'user' ? 'UTILISATEUR' : 'ASSISTANT GAIA'}</span>
                            <span className="bubble-time">{new Date(msg.created_at).toLocaleTimeString()}</span>
                          </div>
                          <div className="bubble-content">{msg.content}</div>
                          {msg.message_digest && (
                            <div className="bubble-digest" title={`SHA-256 : ${msg.message_digest}`}>
                              sha256 : {msg.message_digest.substring(0, 10)}...
                            </div>
                          )}
                        </div>
                      ))
                    )}

                    {/* Live Streaming Delta Bubble */}
                    {isStreaming && (
                      <div className="chat-bubble-wrap bubble-assistant streaming" data-testid="streaming-bubble">
                        <div className="bubble-header">
                          <span className="bubble-role">ASSISTANT GAIA (EN FLUX)</span>
                          <span className="streaming-indicator">●</span>
                        </div>
                        <div className="bubble-content">
                          {streamDelta || <span className="stream-waiting">Traitement en cours...</span>}
                        </div>
                      </div>
                    )}

                    <div ref={messagesEndRef} />
                  </div>

                  {/* Message Composer */}
                  <form className="chat-composer" onSubmit={handleSend}>
                    <textarea
                      data-testid="chat-message-input"
                      className="chat-message-textarea"
                      placeholder={
                        currentConversation?.provider === 'ollama'
                          ? 'Message Ollama local... (Entrée pour envoyer)'
                          : 'Message cloud distant (Exige une confirmation Trust=0 à usage unique)...'
                      }
                      value={inputText}
                      onChange={(e) => setInputText(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' && !e.shiftKey) {
                          e.preventDefault();
                          handleSend();
                        }
                      }}
                      disabled={!activeConversationId || isStreaming}
                      rows={2}
                      aria-label="Saisie du message de chat"
                    />

                    <div className="composer-actions">
                      {isStreaming ? (
                        <button
                          type="button"
                          className="btn-copper-danger"
                          data-testid="chat-cancel-btn"
                          onClick={handleCancelStream}
                          aria-label="Interrompre la génération"
                        >
                          Interrompre
                        </button>
                      ) : (
                        <button
                          type="submit"
                          className="btn-copper-primary"
                          data-testid="chat-send-btn"
                          disabled={!activeConversationId || !inputText.trim() || isStreaming}
                          aria-label="Envoyer le message"
                        >
                          Envoyer
                        </button>
                      )}
                    </div>
                  </form>
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="chat-stage-instrument-strip"
                ariaLabel="Bandeau d'instruments du dialogue IA"
                items={[
                  {
                    id: 'chat-telemetry-status',
                    label: 'ÉTAT DE LIAISON',
                    badge: isStreaming ? 'TRANSMISSION' : 'PRÊT',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>CANAL : {currentConversation?.provider.toUpperCase() || 'LOCAL'}</span>
                        <span>SÉLECTION : {currentConversation?.model || '—'}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'chat-telemetry-tokens',
                    label: 'BUFFER CONVERSATION',
                    badge: `${messages.length} MSG`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>ESTIMATION : ~{totalTokensEstimated} TOKENS</span>
                        <span>MESSAGES : {messages.length}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'chat-telemetry-trust',
                    label: 'SÉCURITÉ TRUST=0',
                    badge: 'STRICT',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>HASH SHA-256 LIÉ</span>
                        <span>ZÉRO FUITE IDENTIFIANT</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone" data-testid="chat-inspector-zone">
              <div className="industrial-meta-inspector-card">
                {onSetCredential && onDeleteCredential ? (
                  <ProviderRailSection
                    providers={providers}
                    onSetCredential={onSetCredential}
                    onDeleteCredential={onDeleteCredential}
                  />
                ) : null}

                <AuditLogRailSection
                  entries={auditLogs}
                  onRefresh={onAuditLogUpdated}
                />
              </div>

              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="chat-stage-gauge"
                  label="ACTIVITÉ SESSION"
                  value={Math.min(100, messages.length * 10)}
                  min={0}
                  max={100}
                  unit="%"
                  variant="copper"
                  captionText={`${messages.length} MSG`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>

      {/* Trust=0 Cloud Confirmation Modal */}
      {pendingDraft && (
        <Trust0ConfirmationModal
          draft={pendingDraft}
          promptPreview={pendingPrompt}
          onConfirm={handleConfirmDraft}
          onDeny={handleDenyDraft}
          isSubmitting={isConfirming}
        />
      )}
    </div>
  );
}

export default ChatStage;
