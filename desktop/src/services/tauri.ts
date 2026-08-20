import {
  AppInfo,
  ModuleMetadata,
  ProviderStatus,
  ConfirmationDraftRequest,
  ConfirmationDraft,
  ConfirmationDecision,
  AuditFilter,
  AuditEntry,
  Conversation,
  ChatMessage,
  SendChatMessagePayload,
  ChatStreamEvent,
} from '../types';

export interface TauriBackend {
  getAppInfo(): Promise<AppInfo>;
  listModules(): Promise<ModuleMetadata[]>;
  checkModule(slug: string): Promise<boolean>;
  requestConfirmationDraft(req: ConfirmationDraftRequest): Promise<ConfirmationDraft>;
  confirmDraft(decision: ConfirmationDecision): Promise<ConfirmationDraft | null>;
  queryAuditLogs(filter?: AuditFilter): Promise<AuditEntry[]>;
  createConversation(title: string, provider: string, model: string): Promise<Conversation>;
  listConversations(): Promise<Conversation[]>;
  getConversation(id: string): Promise<Conversation | null>;
  listMessages(conversationId: string): Promise<ChatMessage[]>;
  deleteConversation(id: string): Promise<void>;
  updateConversationProviderAndModel(id: string, provider: string, model: string): Promise<void>;
  sendChatMessage(payload: SendChatMessagePayload): Promise<string>;
  cancelChatStream(conversationId: string): Promise<void>;
  setProviderCredential(provider: string, apiKey: string): Promise<void>;
  deleteProviderCredential(provider: string): Promise<void>;
  listProvidersStatus(): Promise<ProviderStatus[]>;
  listenChatStream(
    conversationId: string,
    handler: (event: ChatStreamEvent) => void
  ): Promise<() => void>;
}

export class MockTauriBackend implements TauriBackend {
  private modules: ModuleMetadata[] = [
    {
      id: 'hub',
      name: 'Hub',
      description: 'System command center and quick actions',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'chat',
      name: 'Chat',
      description: 'Local & Verified Cloud LLM interface',
      version: '0.1.0',
      enabled: true,
    },
  ];

  private providers: ProviderStatus[] = [
    {
      id: 'ollama',
      name: 'Ollama (Local)',
      enabled: true,
      requires_confirmation: false,
      has_key: true,
    },
    {
      id: 'openrouter',
      name: 'OpenRouter',
      enabled: false,
      requires_confirmation: true,
      has_key: false,
    },
    {
      id: 'compatible_cloud',
      name: 'Compatible Cloud',
      enabled: false,
      requires_confirmation: true,
      has_key: false,
    },
  ];

  private conversations: Conversation[] = [];
  private messages: Record<string, ChatMessage[]> = {};
  private auditLogs: AuditEntry[] = [];
  private activeDrafts: Record<string, ConfirmationDraft> = {};
  private streamListeners: Record<string, ((event: ChatStreamEvent) => void)[]> = {};

  async getAppInfo(): Promise<AppInfo> {
    return {
      name: 'Gaia-OS',
      version: '0.1.0',
      active_modules: this.modules,
    };
  }

  async listModules(): Promise<ModuleMetadata[]> {
    return [...this.modules];
  }

  async checkModule(slug: string): Promise<boolean> {
    const mod = this.modules.find(m => m.id === slug);
    return mod ? mod.enabled : false;
  }

  async requestConfirmationDraft(req: ConfirmationDraftRequest): Promise<ConfirmationDraft> {
    const token = `trust0_mock_${Math.random().toString(36).substring(2, 10)}`;
    const now = new Date().toISOString();
    const expiresAt = new Date(Date.now() + 60000).toISOString();
    const draft: ConfirmationDraft = {
      token,
      conversation_id: req.conversation_id,
      provider: req.provider,
      message_digest: req.message_digest,
      description: req.description,
      created_at: now,
      expires_at: expiresAt,
    };
    this.activeDrafts[token] = draft;

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: now,
      conversation_id: req.conversation_id,
      provider: req.provider,
      action: 'draft_confirmation',
      outcome: 'pending',
      message_digest: req.message_digest,
      details: { action_type: 'issue_draft', description: req.description },
    });

    return draft;
  }

  async confirmDraft(decision: ConfirmationDecision): Promise<ConfirmationDraft | null> {
    const draft = this.activeDrafts[decision.token];
    delete this.activeDrafts[decision.token];

    const now = new Date().toISOString();

    if (!draft) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: now,
        conversation_id: decision.conversation_id,
        provider: decision.provider,
        action: 'token_replay_rejected',
        outcome: 'denied',
        message_digest: decision.message_digest,
        details: { reason: 'token_not_found_or_consumed' },
      });
      throw new Error('Token not found or already consumed');
    }

    if (!decision.confirmed) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: now,
        conversation_id: decision.conversation_id,
        provider: decision.provider,
        action: 'token_denied',
        outcome: 'denied',
        message_digest: decision.message_digest,
        details: { reason: 'user_denied' },
      });
      return null;
    }

    if (draft.provider !== decision.provider) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: now,
        conversation_id: decision.conversation_id,
        provider: decision.provider,
        action: 'provider_mismatch_rejected',
        outcome: 'denied',
        message_digest: decision.message_digest,
        details: { expected: draft.provider, actual: decision.provider },
      });
      throw new Error(`Provider mismatch: expected ${draft.provider}, got ${decision.provider}`);
    }

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: now,
      conversation_id: decision.conversation_id,
      provider: decision.provider,
      action: 'confirm_send',
      outcome: 'allowed',
      message_digest: decision.message_digest,
      details: { status: 'confirmed_valid' },
    });

    return draft;
  }

  async queryAuditLogs(filter?: AuditFilter): Promise<AuditEntry[]> {
    let logs = [...this.auditLogs];
    if (filter) {
      if (filter.conversation_id) {
        logs = logs.filter(l => l.conversation_id === filter.conversation_id);
      }
      if (filter.provider) {
        logs = logs.filter(l => l.provider === filter.provider);
      }
      if (filter.action) {
        logs = logs.filter(l => l.action === filter.action);
      }
      if (filter.outcome) {
        logs = logs.filter(l => l.outcome === filter.outcome);
      }
      if (filter.offset) {
        logs = logs.slice(filter.offset);
      }
      if (filter.limit) {
        logs = logs.slice(0, filter.limit);
      }
    }
    return logs;
  }

  async createConversation(title: string, provider: string, model: string): Promise<Conversation> {
    const id = `conv_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`;
    const now = new Date().toISOString();
    const conv: Conversation = {
      id,
      title,
      provider,
      model,
      created_at: now,
      updated_at: now,
    };
    this.conversations.unshift(conv);
    this.messages[id] = [];
    return conv;
  }

  async listConversations(): Promise<Conversation[]> {
    return [...this.conversations];
  }

  async getConversation(id: string): Promise<Conversation | null> {
    return this.conversations.find(c => c.id === id) || null;
  }

  async listMessages(conversationId: string): Promise<ChatMessage[]> {
    return this.messages[conversationId] || [];
  }

  async deleteConversation(id: string): Promise<void> {
    this.conversations = this.conversations.filter(c => c.id !== id);
    delete this.messages[id];
  }

  async updateConversationProviderAndModel(id: string, provider: string, model: string): Promise<void> {
    const conv = this.conversations.find(c => c.id === id);
    if (conv) {
      conv.provider = provider;
      conv.model = model;
      conv.updated_at = new Date().toISOString();
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: id,
        provider,
        action: 'provider_switch',
        outcome: 'allowed',
        message_digest: null,
        details: { model },
      });
    }
  }

  async sendChatMessage(payload: SendChatMessagePayload): Promise<string> {
    const conv = this.conversations.find(c => c.id === payload.conversation_id);
    if (!conv) {
      throw new Error(`Conversation not found: ${payload.conversation_id}`);
    }

    const isCloud = conv.provider !== 'ollama';
    if (isCloud && !payload.confirmation_token) {
      throw new Error('Confirmation required for external provider');
    }

    const now = new Date().toISOString();
    const userMsg: ChatMessage = {
      id: `msg_user_${Date.now()}`,
      conversation_id: payload.conversation_id,
      role: 'user',
      content: payload.content,
      message_digest: 'mock_digest',
      created_at: now,
    };

    if (!this.messages[payload.conversation_id]) {
      this.messages[payload.conversation_id] = [];
    }
    this.messages[payload.conversation_id].push(userMsg);

    if (!isCloud) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: now,
        conversation_id: payload.conversation_id,
        provider: 'ollama',
        action: 'local_send',
        outcome: 'allowed',
        message_digest: 'mock_digest',
        details: { model: conv.model },
      });
    }

    // Trigger mock stream events
    const listeners = this.streamListeners[payload.conversation_id] || [];
    const fullResponse = `[${conv.provider.toUpperCase()}] Echo: ${payload.content}`;

    listeners.forEach(l => l({
      type: 'start',
      payload: {
        conversation_id: payload.conversation_id,
        provider: conv.provider,
        model: conv.model,
      },
    }));

    // Emit deltas
    listeners.forEach(l => l({
      type: 'delta',
      payload: {
        conversation_id: payload.conversation_id,
        delta: fullResponse,
      },
    }));

    listeners.forEach(l => l({
      type: 'done',
      payload: {
        conversation_id: payload.conversation_id,
        full_response: fullResponse,
      },
    }));

    const assistantMsg: ChatMessage = {
      id: `msg_asst_${Date.now()}`,
      conversation_id: payload.conversation_id,
      role: 'assistant',
      content: fullResponse,
      message_digest: null,
      created_at: new Date().toISOString(),
    };
    this.messages[payload.conversation_id].push(assistantMsg);

    return fullResponse;
  }

  async cancelChatStream(conversationId: string): Promise<void> {
    const listeners = this.streamListeners[conversationId] || [];
    listeners.forEach(l => l({
      type: 'cancelled',
      payload: { conversation_id: conversationId },
    }));
  }

  async setProviderCredential(provider: string, apiKey: string): Promise<void> {
    const p = this.providers.find(pr => pr.id === provider);
    if (p) {
      p.has_key = Boolean(apiKey);
      p.enabled = Boolean(apiKey);
    }
  }

  async deleteProviderCredential(provider: string): Promise<void> {
    const p = this.providers.find(pr => pr.id === provider);
    if (p) {
      p.has_key = false;
      p.enabled = false;
    }
  }

  async listProvidersStatus(): Promise<ProviderStatus[]> {
    return [...this.providers];
  }

  async listenChatStream(
    conversationId: string,
    handler: (event: ChatStreamEvent) => void
  ): Promise<() => void> {
    if (!this.streamListeners[conversationId]) {
      this.streamListeners[conversationId] = [];
    }
    this.streamListeners[conversationId].push(handler);

    return () => {
      this.streamListeners[conversationId] = (this.streamListeners[conversationId] || []).filter(
        h => h !== handler
      );
    };
  }

  // Test helper to simulate server-side stream event
  emitStreamEvent(conversationId: string, event: ChatStreamEvent) {
    const listeners = this.streamListeners[conversationId] || [];
    listeners.forEach(l => l(event));
  }
}

export class RealTauriBackend implements TauriBackend {
  private async getInvoke() {
    try {
      const core = await import('@tauri-apps/api/core');
      return core.invoke;
    } catch {
      throw new Error('Tauri core API not available');
    }
  }

  private async getListen() {
    try {
      const eventModule = await import('@tauri-apps/api/event');
      return eventModule.listen;
    } catch {
      throw new Error('Tauri event API not available');
    }
  }

  async getAppInfo(): Promise<AppInfo> {
    const invoke = await this.getInvoke();
    return invoke<AppInfo>('get_app_info');
  }

  async listModules(): Promise<ModuleMetadata[]> {
    const invoke = await this.getInvoke();
    return invoke<ModuleMetadata[]>('list_modules');
  }

  async checkModule(slug: string): Promise<boolean> {
    const invoke = await this.getInvoke();
    return invoke<boolean>('check_module', { slug });
  }

  async requestConfirmationDraft(req: ConfirmationDraftRequest): Promise<ConfirmationDraft> {
    const invoke = await this.getInvoke();
    return invoke<ConfirmationDraft>('request_confirmation_draft', { req });
  }

  async confirmDraft(decision: ConfirmationDecision): Promise<ConfirmationDraft | null> {
    const invoke = await this.getInvoke();
    return invoke<ConfirmationDraft | null>('confirm_draft', { decision });
  }

  async queryAuditLogs(filter?: AuditFilter): Promise<AuditEntry[]> {
    const invoke = await this.getInvoke();
    return invoke<AuditEntry[]>('query_audit_logs', { filter });
  }

  async createConversation(title: string, provider: string, model: string): Promise<Conversation> {
    const invoke = await this.getInvoke();
    return invoke<Conversation>('create_conversation', { title, provider, model });
  }

  async listConversations(): Promise<Conversation[]> {
    const invoke = await this.getInvoke();
    return invoke<Conversation[]>('list_conversations');
  }

  async getConversation(id: string): Promise<Conversation | null> {
    const invoke = await this.getInvoke();
    return invoke<Conversation | null>('get_conversation', { id });
  }

  async listMessages(conversationId: string): Promise<ChatMessage[]> {
    const invoke = await this.getInvoke();
    return invoke<ChatMessage[]>('list_messages', { conversationId });
  }

  async deleteConversation(id: string): Promise<void> {
    const invoke = await this.getInvoke();
    return invoke<void>('delete_conversation', { id });
  }

  async updateConversationProviderAndModel(id: string, provider: string, model: string): Promise<void> {
    const invoke = await this.getInvoke();
    return invoke<void>('update_conversation_provider_and_model', { id, provider, model });
  }

  async sendChatMessage(payload: SendChatMessagePayload): Promise<string> {
    const invoke = await this.getInvoke();
    return invoke<string>('send_chat_message', { payload });
  }

  async cancelChatStream(conversationId: string): Promise<void> {
    const invoke = await this.getInvoke();
    return invoke<void>('cancel_chat_stream', { conversationId });
  }

  async setProviderCredential(provider: string, apiKey: string): Promise<void> {
    const invoke = await this.getInvoke();
    return invoke<void>('set_provider_credential', { provider, apiKey });
  }

  async deleteProviderCredential(provider: string): Promise<void> {
    const invoke = await this.getInvoke();
    return invoke<void>('delete_provider_credential', { provider });
  }

  async listProvidersStatus(): Promise<ProviderStatus[]> {
    const invoke = await this.getInvoke();
    return invoke<ProviderStatus[]>('list_providers_status');
  }

  async listenChatStream(
    conversationId: string,
    handler: (event: ChatStreamEvent) => void
  ): Promise<() => void> {
    const listen = await this.getListen();
    const eventName = `chat-stream:${conversationId}`;
    const unlisten = await listen<ChatStreamEvent>(eventName, (e) => {
      handler(e.payload);
    });
    return unlisten;
  }
}

// Global active backend singleton
let activeBackend: TauriBackend =
  typeof window !== 'undefined' && (window as unknown as { __TAURI_INTERNALS__?: unknown }).__TAURI_INTERNALS__
    ? new RealTauriBackend()
    : new MockTauriBackend();

export function setTauriBackend(backend: TauriBackend): void {
  activeBackend = backend;
}

export function getTauriBackend(): TauriBackend {
  return activeBackend;
}

export function resetTauriBackend(): void {
  activeBackend =
    typeof window !== 'undefined' && (window as unknown as { __TAURI_INTERNALS__?: unknown }).__TAURI_INTERNALS__
      ? new RealTauriBackend()
      : new MockTauriBackend();
}
