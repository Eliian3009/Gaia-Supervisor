import React, { useState, useEffect, useRef } from 'react';
import {
  Conversation,
  ChatMessage,
  ProviderStatus,
  ConfirmationDraft,
  ChatStreamEvent,
} from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { sha256Hex } from '../../utils/crypto';
import { Trust0ConfirmationModal } from '../../components/copper-console/Trust0ConfirmationModal';

export interface ChatStageProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  providers: ProviderStatus[];
  onSelectConversation?: (id: string) => void;
  onNewConversation: () => void;
  onDeleteConversation?: (id: string) => void;
  onConversationUpdated?: () => void;
  onAuditLogUpdated?: () => void;
}

export function ChatStage({
  conversations,
  activeConversationId,
  providers,
  onNewConversation,
  onConversationUpdated,
  onAuditLogUpdated,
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
        ? 'qwen2.5:3b'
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
          description: `Cloud Chat Prompt (${prompt.length} chars)`,
        });

        setPendingDraft(draft);
        setPendingPrompt(prompt);
        onAuditLogUpdated?.();
      } catch (err) {
        setErrorMessage(`Failed to issue confirmation draft: ${err}`);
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
        throw new Error('Confirmation was rejected');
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
      console.error('Denial error', err);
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

  return (
    <div data-testid="chat-stage" className="chat-stage">
      {/* Top Conversation Header & Controls */}
      <div className="chat-stage-header">
        <div className="chat-header-left">
          <h1 className="stage-title">
            {currentConversation ? currentConversation.title : 'Chat Module'}
          </h1>
          <div className="chat-provider-controls">
            <label className="control-label" htmlFor="provider-select">Provider:</label>
            <select
              id="provider-select"
              data-testid="provider-select"
              className="copper-select"
              value={currentConversation?.provider || 'ollama'}
              onChange={(e) => handleProviderChange(e.target.value)}
              disabled={!activeConversationId || isStreaming}
            >
              {providers.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} {p.requires_confirmation ? '(Trust=0 Cloud)' : '(Local)'}
                </option>
              ))}
            </select>

            <label className="control-label" htmlFor="model-select">Model:</label>
            <input
              id="model-select"
              type="text"
              data-testid="model-input"
              className="copper-input-sm"
              value={currentConversation?.model || 'qwen2.5:3b'}
              onChange={(e) => handleModelChange(e.target.value)}
              disabled={!activeConversationId || isStreaming}
            />
          </div>
        </div>

        <div className="chat-header-actions">
          <button
            type="button"
            className="btn-copper-primary"
            data-testid="new-conversation-btn"
            onClick={onNewConversation}
          >
            + New Conversation
          </button>
        </div>
      </div>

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
            <h3>No Messages Yet</h3>
            <p>
              Send a message to start conversing with{' '}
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
                <span className="bubble-role">{msg.role.toUpperCase()}</span>
                <span className="bubble-time">{new Date(msg.created_at).toLocaleTimeString()}</span>
              </div>
              <div className="bubble-content">{msg.content}</div>
              {msg.message_digest && (
                <div className="bubble-digest" title={`SHA-256: ${msg.message_digest}`}>
                  sha256: {msg.message_digest.substring(0, 10)}...
                </div>
              )}
            </div>
          ))
        )}

        {/* Live Streaming Delta Bubble */}
        {isStreaming && (
          <div className="chat-bubble-wrap bubble-assistant streaming" data-testid="streaming-bubble">
            <div className="bubble-header">
              <span className="bubble-role">ASSISTANT (STREAMING)</span>
              <span className="streaming-indicator">●</span>
            </div>
            <div className="bubble-content">
              {streamDelta || <span className="stream-waiting">Thinking...</span>}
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
              ? 'Message local Ollama... (Press Enter to send)'
              : 'Message cloud provider (Requires Trust=0 single-use confirmation)...'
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
        />

        <div className="composer-actions">
          {isStreaming ? (
            <button
              type="button"
              className="btn-copper-danger"
              data-testid="chat-cancel-btn"
              onClick={handleCancelStream}
            >
              Cancel
            </button>
          ) : (
            <button
              type="submit"
              className="btn-copper-primary"
              data-testid="chat-send-btn"
              disabled={!activeConversationId || !inputText.trim() || isStreaming}
            >
              Send
            </button>
          )}
        </div>
      </form>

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
