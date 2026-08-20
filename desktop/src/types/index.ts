export interface ModuleMetadata {
  id: string;
  name: string;
  description: string;
  version: string;
  enabled: boolean;
}

export interface AppInfo {
  name: string;
  version: string;
  active_modules: ModuleMetadata[];
}

export interface ProviderStatus {
  id: string;
  name: string;
  enabled: boolean;
  requires_confirmation: boolean;
  has_key: boolean;
}

export interface ConfirmationDraftRequest {
  conversation_id: string;
  provider: string;
  message_digest: string;
  description: string;
}

export interface ConfirmationDraft {
  token: string;
  conversation_id: string;
  provider: string;
  message_digest: string;
  description: string;
  created_at: string;
  expires_at: string;
}

export interface ConfirmationDecision {
  token: string;
  conversation_id: string;
  provider: string;
  message_digest: string;
  confirmed: boolean;
}

export type AuditAction =
  | 'draft_confirmation'
  | 'confirm_send'
  | 'token_denied'
  | 'token_expired'
  | 'token_replay_rejected'
  | 'provider_mismatch_rejected'
  | 'digest_mismatch_rejected'
  | 'conversation_mismatch_rejected'
  | 'local_send'
  | 'provider_switch';

export type AuditOutcome = 'allowed' | 'denied' | 'pending' | 'failed';

export interface AuditEntry {
  id: string;
  timestamp: string;
  conversation_id: string | null;
  provider: string;
  action: AuditAction;
  outcome: AuditOutcome;
  message_digest: string | null;
  details: Record<string, string>;
}

export interface AuditFilter {
  conversation_id?: string;
  provider?: string;
  action?: AuditAction;
  outcome?: AuditOutcome;
  limit?: number;
  offset?: number;
}

export interface Conversation {
  id: string;
  title: string;
  provider: string;
  model: string;
  created_at: string;
  updated_at: string;
}

export type MessageRole = 'user' | 'assistant' | 'system';

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: MessageRole;
  content: string;
  message_digest: string | null;
  created_at: string;
}

export interface SendChatMessagePayload {
  conversation_id: string;
  content: string;
  confirmation_token: string | null;
}

export type ChatStreamEvent =
  | { type: 'start'; payload: { conversation_id: string; provider: string; model: string } }
  | { type: 'delta'; payload: { conversation_id: string; delta: string } }
  | { type: 'done'; payload: { conversation_id: string; full_response: string } }
  | { type: 'error'; payload: { conversation_id: string; error: string } }
  | { type: 'cancelled'; payload: { conversation_id: string } };
