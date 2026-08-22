export interface ModuleMetadata {
  id: string;
  name: string;
  description: string;
  version: string;
  enabled: boolean;
}

export interface LocalTelemetry {
  cpu_usage_percent: number;
  used_memory_mb: number;
  total_memory_mb: number;
  memory_usage_percent: number;
  host_name: string;
  os_name: string;
  uptime_seconds: number;
  is_simulated: boolean;
  source: string;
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
  | 'provider_switch'
  | 'productivity_create'
  | 'productivity_update'
  | 'productivity_archive'
  | 'productivity_unarchive'
  | 'productivity_search'
  | 'knowledge_workspace_register'
  | 'knowledge_index'
  | 'knowledge_search'
  | 'system_telemetry_read'
  | 'system_snapshot_read'
  | 'health_diagnostic_run'
  | 'network_telemetry_read'
  | 'network_snapshot_read'
  | 'network_diagnostic_run';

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

export interface Note {
  id: string;
  title: string;
  content: string;
  tags: string[];
  archived: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateNoteInput {
  title: string;
  content: string;
  tags?: string[];
}

export interface UpdateNoteInput {
  title?: string;
  content?: string;
  tags?: string[];
}

export interface Contact {
  id: string;
  name: string;
  email: string | null;
  phone: string | null;
  company: string | null;
  notes: string | null;
  tags: string[];
  archived: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateContactInput {
  name: string;
  email?: string | null;
  phone?: string | null;
  company?: string | null;
  notes?: string | null;
  tags?: string[];
}

export interface UpdateContactInput {
  name?: string;
  email?: string | null;
  phone?: string | null;
  company?: string | null;
  notes?: string | null;
  tags?: string[];
}

export interface AgendaEvent {
  id: string;
  title: string;
  description: string | null;
  location: string | null;
  start_time: string;
  end_time: string | null;
  all_day: boolean;
  tags: string[];
  archived: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateEventInput {
  title: string;
  description?: string | null;
  location?: string | null;
  start_time: string;
  end_time?: string | null;
  all_day?: boolean;
  tags?: string[];
}

export interface UpdateEventInput {
  title?: string;
  description?: string | null;
  location?: string | null;
  start_time?: string;
  end_time?: string | null;
  all_day?: boolean;
  tags?: string[];
}

export type ProductivityRoute = 'notes' | 'contacts' | 'agenda';

export type KnowledgeRoute = 'fichiers' | 'savoir';

export type SystemOperationsRoute = 'system' | 'sante';

export type NetworkOperationsRoute = 'reseau' | 'connexion';

export type AppRoute = 'hub' | 'chat' | ProductivityRoute | KnowledgeRoute | SystemOperationsRoute | NetworkOperationsRoute;

// System & Health Types

export type HealthStatus = 'normal' | 'degraded' | 'critical';

export type SubsystemKind =
  | 'cpu'
  | 'memory'
  | 'disk'
  | 'os'
  | 'process'
  | 'collector';

export interface ProcessInfo {
  pid: number;
  name: string;
  cpu_usage_percent: number;
  memory_mb: number;
}

export interface CpuTelemetry {
  usage_percent: number | null;
  core_count: number | null;
  brand: string | null;
  frequency_mhz: number | null;
}

export interface MemoryTelemetry {
  total_mb: number | null;
  used_mb: number | null;
  free_mb: number | null;
  usage_percent: number | null;
}

export interface SwapTelemetry {
  total_mb: number | null;
  used_mb: number | null;
  usage_percent: number | null;
}

export interface OsTelemetry {
  name: string | null;
  kernel_version: string | null;
  os_version: string | null;
  host_name: string | null;
  uptime_seconds: number | null;
}

export interface DiskTelemetry {
  mount_point: string;
  name: string;
  file_system: string;
  total_mb: number;
  available_mb: number;
  usage_percent: number;
  is_removable: boolean;
}

export interface ProcessSummaryTelemetry {
  total_processes: number | null;
  running_processes: number | null;
  top_cpu_processes: ProcessInfo[];
  top_memory_processes: ProcessInfo[];
}

export interface SystemSnapshot {
  source: string;
  collected_at: string;
  is_simulated: boolean;
  cpu: CpuTelemetry;
  memory: MemoryTelemetry;
  swap: SwapTelemetry;
  os: OsTelemetry;
  disks: DiskTelemetry[];
  process_summary: ProcessSummaryTelemetry;
}

export interface SystemTelemetrySummary {
  cpu_usage_percent: number;
  used_memory_mb: number;
  total_memory_mb: number;
  memory_usage_percent: number;
  host_name: string;
  os_name: string;
  uptime_seconds: number;
  is_simulated: boolean;
  source: string;
}

export interface HealthIssue {
  subsystem: SubsystemKind;
  severity: HealthStatus;
  message: string;
  metric_value: string | null;
  threshold: string | null;
}

export interface RemediationGuidance {
  subsystem: SubsystemKind;
  suggestion: string;
  is_safe_read_only: boolean;
}

export interface HealthDiagnostic {
  source: string;
  evaluated_at: string;
  status: HealthStatus;
  issues: HealthIssue[];
  remediation_guidance: RemediationGuidance[];
  snapshot: SystemSnapshot;
}

export interface Workspace {
  id: string;
  root_path: string;
  label: string | null;
  registered_at: string;
}

export interface IndexedFile {
  id: string;
  workspace_id: string;
  relative_path: string;
  file_name: string;
  extension: string | null;
  size_bytes: number;
  indexed_at: string;
}

export interface IndexedFileContent {
  id: string;
  workspace_id: string;
  relative_path: string;
  file_name: string;
  extension: string | null;
  size_bytes: number;
  indexed_at: string;
  content: string;
}

export interface SearchResult {
  file_id: string;
  workspace_id: string;
  relative_path: string;
  file_name: string;
  snippet: string;
  rank: number;
}

export interface IndexSummary {
  workspace_id: string;
  files_indexed: number;
  files_skipped: number;
  bytes_indexed: number;
}

// Network & Connectivity Discovery Types

export type NetworkHealthStatus = 'normal' | 'degraded' | 'critical';

export type NetworkSubsystemKind =
  | 'interface'
  | 'connectivity'
  | 'dns'
  | 'wifi'
  | 'bluetooth'
  | 'collector';

export type InterfaceType =
  | 'ethernet'
  | 'wifi'
  | 'loopback'
  | 'virtual'
  | 'bridge'
  | 'other';

export type ConnectivityKind =
  | 'online'
  | 'local_only'
  | 'offline'
  | 'unknown';

export type AdapterState =
  | 'available'
  | 'disabled'
  | 'unavailable'
  | 'not_supported';

export interface NetworkInterfaceSummary {
  name: string;
  display_name: string | null;
  mac_address: string | null;
  ips: string[];
  is_up: boolean;
  is_loopback: boolean;
  interface_type: InterfaceType;
  received_bytes: number;
  transmitted_bytes: number;
  received_packets: number;
  transmitted_packets: number;
  errors_on_receive: number;
  errors_on_transmit: number;
}

export interface ConnectivityStatus {
  status: ConnectivityKind;
  default_gateway: string | null;
  dns_servers: string[];
  hostname: string | null;
  ipv4_available: boolean;
  ipv6_available: boolean;
}

export interface WifiAdapterStatus {
  is_available: boolean;
  state: AdapterState;
  adapter_name: string | null;
  ssid: string | null;
  signal_strength_percent: number | null;
  security_type: string | null;
  is_hardware_enabled: boolean | null;
  unavailable_reason: string | null;
}

export interface BluetoothAdapterStatus {
  is_available: boolean;
  state: AdapterState;
  adapter_name: string | null;
  is_powered: boolean | null;
  paired_devices_count: number | null;
  unavailable_reason: string | null;
}

export interface NetworkSnapshot {
  source: string;
  collected_at: string;
  is_simulated: boolean;
  interfaces: NetworkInterfaceSummary[];
  connectivity: ConnectivityStatus;
  wifi: WifiAdapterStatus;
  bluetooth: BluetoothAdapterStatus;
}

export interface NetworkTelemetrySummary {
  total_interfaces: number;
  active_interfaces: number;
  total_received_bytes: number;
  total_transmitted_bytes: number;
  connectivity_status: ConnectivityKind;
  is_simulated: boolean;
  source: string;
}

export interface NetworkHealthIssue {
  subsystem: NetworkSubsystemKind;
  severity: NetworkHealthStatus;
  message: string;
  metric_value: string | null;
  threshold: string | null;
}

export interface NetworkRemediationGuidance {
  subsystem: NetworkSubsystemKind;
  suggestion: string;
  is_safe_read_only: boolean;
}

export interface NetworkHealthDiagnostic {
  source: string;
  evaluated_at: string;
  status: NetworkHealthStatus;
  issues: NetworkHealthIssue[];
  remediation_guidance: NetworkRemediationGuidance[];
  snapshot: NetworkSnapshot;
}

