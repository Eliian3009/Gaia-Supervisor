import {
  AppInfo,
  LocalTelemetry,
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
  Note,
  CreateNoteInput,
  UpdateNoteInput,
  Contact,
  CreateContactInput,
  UpdateContactInput,
  AgendaEvent,
  CreateEventInput,
  UpdateEventInput,
  Workspace,
  IndexedFile,
  IndexedFileContent,
  SearchResult,
  IndexSummary,
  SystemTelemetrySummary,
  SystemSnapshot,
  HealthDiagnostic,
  NetworkTelemetrySummary,
  NetworkSnapshot,
  NetworkHealthDiagnostic,
  DeepDiagnosticReport,
  ServiceStatus,
  ImageGenerationRequest,
  ImageGenerationResult,
  DreamEntry,
  VoiceStatus,
  SkillSummary,
  GitRepoStatus,
  MailConfigStatus,
  DeployInventory,
  SensorsReport,
  AutopilotPlan,
  CodeSymbol,
  DecryptPreviewRequest,
  DecryptPreview,
  DecryptResult,
  NetworkConnectionCapabilities,
  NetworkConnectionPreview,
  NetworkConnectionDraftRequest,
  NetworkConnectionDraft,
  NetworkConnectionDecision,
  NetworkConnectionResult,
  NetworkConnectionAction,
  NetworkConnectionTarget,
} from '../types';

export interface TauriBackend {
  getLocalTelemetry(): Promise<LocalTelemetry>;
  getSystemTelemetry(): Promise<SystemTelemetrySummary>;
  getSystemSnapshot(): Promise<SystemSnapshot>;
  runLocalDiagnostic(): Promise<HealthDiagnostic>;
  getNetworkTelemetry(): Promise<NetworkTelemetrySummary>;
  getNetworkSnapshot(): Promise<NetworkSnapshot>;
  runNetworkDiagnostic(): Promise<NetworkHealthDiagnostic>;
  runDeepDiagnostic(): Promise<DeepDiagnosticReport>;
  previewAuthorizedDecrypt(req: DecryptPreviewRequest): Promise<DecryptPreview>;
  requestAuthorizedDecryptDraft(conversationId: string, req: DecryptPreviewRequest): Promise<ConfirmationDraft>;
  confirmAuthorizedDecrypt(decision: ConfirmationDecision, req: DecryptPreviewRequest): Promise<DecryptResult>;
  probeCreateServices(): Promise<ServiceStatus[]>;
  generateImageViaComfyui(req: ImageGenerationRequest): Promise<ImageGenerationResult>;
  dreamSeed(prompt: string): Promise<DreamEntry>;
  probeVoice(): Promise<VoiceStatus>;
  runSecureTerminal(program: string, args: string[]): Promise<{ allowed: boolean; exit_success: boolean; stdout: string; refusal_reason: string | null }>;
  listSkillsRegistry(): Promise<SkillSummary[]>;
  githubRepoStatus(path: string): Promise<GitRepoStatus>;
  mailConfigStatus(): Promise<MailConfigStatus>;
  deployInventory(): Promise<DeployInventory>;
  collectSensorsReport(): Promise<SensorsReport>;
  autopilotPlan(goal: string): Promise<AutopilotPlan>;
  codeGraphScan(): Promise<CodeSymbol[]>;
  studio3dReport(): Promise<{ uprojects: { name: string; path: string }[]; mesh_exports: { path: string; format: string; size_mb: number | null }[]; editor_bridge_implemented: boolean }>;
  listPluginsRegistry(): Promise<{ name: string; version: string; description: string; author: string | null; license: string | null; permissions: string[]; entry: string; tools: string[]; executable_in_rust_runtime: boolean }[]>;
  getNetworkConnectionCapabilities(): Promise<NetworkConnectionCapabilities>;
  previewNetworkConnection(action: NetworkConnectionAction, target: NetworkConnectionTarget): Promise<NetworkConnectionPreview>;
  requestNetworkConnectionDraft(req: NetworkConnectionDraftRequest): Promise<NetworkConnectionDraft>;
  confirmNetworkConnection(decision: NetworkConnectionDecision): Promise<NetworkConnectionResult>;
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
  createNote(input: CreateNoteInput): Promise<Note>;
  getNote(id: string): Promise<Note | null>;
  updateNote(id: string, input: UpdateNoteInput): Promise<Note>;
  archiveNote(id: string): Promise<Note>;
  unarchiveNote(id: string): Promise<Note>;
  listNotes(includeArchived?: boolean): Promise<Note[]>;
  searchNotes(query: string, includeArchived?: boolean): Promise<Note[]>;
  createContact(input: CreateContactInput): Promise<Contact>;
  getContact(id: string): Promise<Contact | null>;
  updateContact(id: string, input: UpdateContactInput): Promise<Contact>;
  archiveContact(id: string): Promise<Contact>;
  unarchiveContact(id: string): Promise<Contact>;
  listContacts(includeArchived?: boolean): Promise<Contact[]>;
  searchContacts(query: string, includeArchived?: boolean): Promise<Contact[]>;
  createEvent(input: CreateEventInput): Promise<AgendaEvent>;
  getEvent(id: string): Promise<AgendaEvent | null>;
  updateEvent(id: string, input: UpdateEventInput): Promise<AgendaEvent>;
  archiveEvent(id: string): Promise<AgendaEvent>;
  unarchiveEvent(id: string): Promise<AgendaEvent>;
  listEvents(includeArchived?: boolean): Promise<AgendaEvent[]>;
  searchEvents(query: string, includeArchived?: boolean): Promise<AgendaEvent[]>;
  registerWorkspace(path: string, label?: string | null): Promise<Workspace>;
  listWorkspaces(): Promise<Workspace[]>;
  indexWorkspace(workspaceId: string): Promise<IndexSummary>;
  indexWorkspaceFile(workspaceId: string, relativePath: string): Promise<IndexedFileContent>;
  listIndexedFiles(workspaceId: string): Promise<IndexedFile[]>;
  getIndexedFile(workspaceId: string, fileId: string): Promise<IndexedFileContent | null>;
  searchKnowledge(query: string, workspaceId?: string | null): Promise<SearchResult[]>;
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
    {
      id: 'notes',
      name: 'Notes',
      description: 'Offline SQLite notes with full-text search and reversible archive',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'contacts',
      name: 'Contacts',
      description: 'Local address book and contact management',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'agenda',
      name: 'Agenda',
      description: 'Local calendar and schedule management',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'fichiers',
      name: 'Fichiers',
      description: 'Explicit local workspace registration and file indexing',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'savoir',
      name: 'Savoir',
      description: 'Local full-text search over indexed workspace files',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'system',
      name: 'System',
      description: 'Local CPU, memory, disks, OS and process telemetry',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'sante',
      name: 'Santé',
      description: 'Local diagnostics, health classifications and safe remediation guidance',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'reseau',
      name: 'Réseau',
      description: 'Local network interfaces, IP addresses, traffic telemetry and truthful status',
      version: '0.1.0',
      enabled: true,
    },
    {
      id: 'connexion',
      name: 'Connexion',
      description: 'Read-only Wi-Fi and Bluetooth adapter capability and diagnostics',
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
  private notes: Note[] = [];
  private contacts: Contact[] = [];
  private events: AgendaEvent[] = [];
  private workspaces: Workspace[] = [];
  private indexedFilesByWorkspace: Record<string, IndexedFile[]> = {};
  private fileContentsById: Record<string, string> = {};
  private indexSummaries: Record<string, IndexSummary> = {};
  private auditLogs: AuditEntry[] = [];
  private activeDrafts: Record<string, ConfirmationDraft> = {};
  private streamListeners: Record<string, ((event: ChatStreamEvent) => void)[]> = {};
  private customSnapshot: SystemSnapshot | null = null;
  private customDiagnostic: HealthDiagnostic | null = null;
  private customNetworkSnapshot: NetworkSnapshot | null = null;
  private customNetworkDiagnostic: NetworkHealthDiagnostic | null = null;
  private customNetworkConnectionCapabilities: NetworkConnectionCapabilities | null = null;
  private networkConnectionDrafts: Record<string, NetworkConnectionDraft> = {};
  private consumedNetworkTokens: Set<string> = new Set();

  setMockSystemSnapshot(snapshot: SystemSnapshot | null) {
    this.customSnapshot = snapshot;
  }

  setMockHealthDiagnostic(diagnostic: HealthDiagnostic | null) {
    this.customDiagnostic = diagnostic;
  }

  setMockNetworkSnapshot(snapshot: NetworkSnapshot | null) {
    this.customNetworkSnapshot = snapshot;
  }

  setMockNetworkDiagnostic(diagnostic: NetworkHealthDiagnostic | null) {
    this.customNetworkDiagnostic = diagnostic;
  }

  setMockNetworkConnectionCapabilities(caps: NetworkConnectionCapabilities | null) {
    this.customNetworkConnectionCapabilities = caps;
  }

  async getLocalTelemetry(): Promise<LocalTelemetry> {
    return {
      cpu_usage_percent: 28.0,
      used_memory_mb: 2048,
      total_memory_mb: 8192,
      memory_usage_percent: 25.0,
      host_name: 'localhost',
      os_name: 'Gaia-OS (Mock)',
      uptime_seconds: 3600,
      is_simulated: true,
      source: 'mock-backend',
    };
  }

  async getSystemTelemetry(): Promise<SystemTelemetrySummary> {
    const snap = await this.getSystemSnapshot();
    const totalMem = snap.memory.total_mb ?? 8192;
    const usedMem = snap.memory.used_mb ?? 2048;
    const memUsage = snap.memory.usage_percent ?? (totalMem > 0 ? (usedMem / totalMem) * 100 : 0);

    return {
      cpu_usage_percent: snap.cpu.usage_percent ?? 28.0,
      used_memory_mb: usedMem,
      total_memory_mb: totalMem,
      memory_usage_percent: memUsage,
      host_name: snap.os.host_name ?? 'localhost',
      os_name: snap.os.name ?? 'Gaia-OS (Mock)',
      uptime_seconds: snap.os.uptime_seconds ?? 3600,
      is_simulated: snap.is_simulated,
      source: snap.source,
    };
  }

  async getSystemSnapshot(): Promise<SystemSnapshot> {
    if (this.customSnapshot) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: null,
        provider: 'local',
        action: 'system_snapshot_read',
        outcome: 'allowed',
        message_digest: null,
        details: { source: this.customSnapshot.source },
      });
      return this.customSnapshot;
    }

    const snapshot: SystemSnapshot = {
      source: 'rust-sysinfo (mock)',
      collected_at: new Date().toISOString(),
      is_simulated: true,
      cpu: {
        usage_percent: 28.5,
        core_count: 8,
        brand: 'Mock Virtual CPU @ 2.4GHz',
        frequency_mhz: 2400,
      },
      memory: {
        total_mb: 16384,
        used_mb: 4096,
        free_mb: 12288,
        usage_percent: 25.0,
      },
      swap: {
        total_mb: 4096,
        used_mb: 512,
        usage_percent: 12.5,
      },
      os: {
        name: 'Gaia-OS Linux (Mock)',
        kernel_version: '6.12.94',
        os_version: '2026.1',
        host_name: 'gaia-station-01',
        uptime_seconds: 14400,
      },
      disks: [
        {
          mount_point: '/',
          name: 'gaia-root',
          file_system: 'ext4',
          total_mb: 250000,
          available_mb: 180000,
          usage_percent: 28.0,
          is_removable: false,
        },
        {
          mount_point: '/var/gaia',
          name: 'gaia-data',
          file_system: 'ext4',
          total_mb: 500000,
          available_mb: 420000,
          usage_percent: 16.0,
          is_removable: false,
        },
      ],
      process_summary: {
        total_processes: 84,
        running_processes: 2,
        top_cpu_processes: [
          { pid: 1042, name: 'gaia-desktop', cpu_usage_percent: 12.4, memory_mb: 210 },
          { pid: 820, name: 'rust-sysinfo-collector', cpu_usage_percent: 4.1, memory_mb: 45 },
          { pid: 312, name: 'sqlite-wal-daemon', cpu_usage_percent: 1.8, memory_mb: 32 },
        ],
        top_memory_processes: [
          { pid: 1042, name: 'gaia-desktop', cpu_usage_percent: 12.4, memory_mb: 210 },
          { pid: 400, name: 'local-model-runner', cpu_usage_percent: 0.5, memory_mb: 180 },
          { pid: 820, name: 'rust-sysinfo-collector', cpu_usage_percent: 4.1, memory_mb: 45 },
        ],
      },
    };

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'local',
      action: 'system_snapshot_read',
      outcome: 'allowed',
      message_digest: null,
      details: { source: snapshot.source },
    });

    return snapshot;
  }

  async runLocalDiagnostic(): Promise<HealthDiagnostic> {
    if (this.customDiagnostic) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: null,
        provider: 'local',
        action: 'health_diagnostic_run',
        outcome: 'allowed',
        message_digest: null,
        details: { status: this.customDiagnostic.status },
      });
      return this.customDiagnostic;
    }

    const snap = await this.getSystemSnapshot();
    const diag: HealthDiagnostic = {
      source: 'gaia-health-rules (mock)',
      evaluated_at: new Date().toISOString(),
      status: 'normal',
      issues: [],
      remediation_guidance: [
        {
          subsystem: 'collector',
          suggestion: 'All local subsystems reporting nominal metrics.',
          is_safe_read_only: true,
        },
      ],
      snapshot: snap,
    };

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'local',
      action: 'health_diagnostic_run',
      outcome: 'allowed',
      message_digest: null,
      details: { status: diag.status },
    });

    return diag;
  }

  async getAppInfo(): Promise<AppInfo> {
    return {
      name: 'Gaia-OS',
      version: '0.1.0',
      active_modules: this.modules,
    };
  }

  async getNetworkTelemetry(): Promise<NetworkTelemetrySummary> {
    const snap = await this.getNetworkSnapshot();
    const totalIfaces = snap.interfaces.length;
    const activeIfaces = snap.interfaces.filter((i) => i.is_up).length;
    const rxBytes = snap.interfaces.reduce((acc, i) => acc + i.received_bytes, 0);
    const txBytes = snap.interfaces.reduce((acc, i) => acc + i.transmitted_bytes, 0);

    return {
      total_interfaces: totalIfaces,
      active_interfaces: activeIfaces,
      total_received_bytes: rxBytes,
      total_transmitted_bytes: txBytes,
      connectivity_status: snap.connectivity.status,
      is_simulated: snap.is_simulated,
      source: snap.source,
    };
  }

  async getNetworkSnapshot(): Promise<NetworkSnapshot> {
    if (this.customNetworkSnapshot) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: null,
        provider: 'local',
        action: 'network_snapshot_read',
        outcome: 'allowed',
        message_digest: null,
        details: { source: this.customNetworkSnapshot.source },
      });
      return this.customNetworkSnapshot;
    }

    const snapshot: NetworkSnapshot = {
      source: 'rust-sysinfo-network (mock)',
      collected_at: new Date().toISOString(),
      is_simulated: true,
      interfaces: [
        {
          name: 'eth0',
          display_name: 'Ethernet Principal',
          mac_address: '02:42:ac:11:00:02',
          ips: ['192.168.1.42/24', 'fe80::42:acff:fe11:2/64'],
          is_up: true,
          is_loopback: false,
          interface_type: 'ethernet',
          received_bytes: 142589000,
          transmitted_bytes: 38450100,
          received_packets: 112000,
          transmitted_packets: 48000,
          errors_on_receive: 0,
          errors_on_transmit: 0,
        },
        {
          name: 'lo',
          display_name: 'Loopback Interface',
          mac_address: null,
          ips: ['127.0.0.1/8', '::1/128'],
          is_up: true,
          is_loopback: true,
          interface_type: 'loopback',
          received_bytes: 8450000,
          transmitted_bytes: 8450000,
          received_packets: 14000,
          transmitted_packets: 14000,
          errors_on_receive: 0,
          errors_on_transmit: 0,
        },
      ],
      connectivity: {
        status: 'online',
        default_gateway: '192.168.1.1',
        dns_servers: ['192.168.1.1', '1.1.1.1'],
        hostname: 'gaia-station-01',
        ipv4_available: true,
        ipv6_available: true,
      },
      wifi: {
        is_available: false,
        state: 'not_supported',
        adapter_name: null,
        ssid: null,
        signal_strength_percent: null,
        security_type: null,
        is_hardware_enabled: null,
        unavailable_reason: 'Non supporté sur cet environnement (headless/CI)',
      },
      bluetooth: {
        is_available: false,
        state: 'not_supported',
        adapter_name: null,
        is_powered: null,
        paired_devices_count: null,
        unavailable_reason: 'Non supporté sur cet environnement (headless/CI)',
      },
    };

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'local',
      action: 'network_snapshot_read',
      outcome: 'allowed',
      message_digest: null,
      details: { source: snapshot.source },
    });

    return snapshot;
  }

  async runNetworkDiagnostic(): Promise<NetworkHealthDiagnostic> {
    if (this.customNetworkDiagnostic) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: null,
        provider: 'local',
        action: 'network_diagnostic_run',
        outcome: 'allowed',
        message_digest: null,
        details: { status: this.customNetworkDiagnostic.status },
      });
      return this.customNetworkDiagnostic;
    }

    const snapshot = await this.getNetworkSnapshot();
    const diagnostic: NetworkHealthDiagnostic = {
      source: 'gaia-network-evaluator (mock)',
      evaluated_at: new Date().toISOString(),
      status: 'normal',
      issues: [],
      remediation_guidance: [
        {
          subsystem: 'connectivity',
          suggestion: 'Connectivité nominale. Passerelles et DNS locaux joignables.',
          is_safe_read_only: true,
        },
      ],
      snapshot,
    };

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'local',
      action: 'network_diagnostic_run',
      outcome: 'allowed',
      message_digest: null,
      details: { status: diagnostic.status },
    });

    return diagnostic;
  }

  async runDeepDiagnostic(): Promise<DeepDiagnosticReport> {
    const report: DeepDiagnosticReport = {
      source: 'mock-deep-collector',
      collected_at: new Date().toISOString(),
      is_simulated: true,
      interfaces: [],
      routes: [
        { destination: '0.0.0.0', gateway: '192.168.1.1', netmask: null, interface: 'eth0', metric: 100 },
      ],
      dns: { servers: ['192.168.1.1'], suffix: 'lan' },
      services_summary: { total_known: null, running_named: ['gaia-core'], stopped_count: null },
      disks: [
        { mount_point: '/', file_system: 'ext4', total_mb: 250000, available_mb: 180000, is_removable: false },
      ],
      permissions: { elevated: false, firewall_state: 'NON DISPONIBLE (mock)', tools_present: [] },
    };
    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'local',
      action: 'network_diagnostic_run',
      outcome: 'allowed',
      message_digest: null,
      details: { action_type: 'deep_diagnostic_run' },
    });
    return report;
  }

  async previewAuthorizedDecrypt(req: DecryptPreviewRequest): Promise<DecryptPreview> {
    // Truthful mock: no key ever exists in the mock vault, so decryption is
    // never confirmable here — mirrors the fail-closed real behavior.
    const exists = this.fileExistsInMock(req.file_path);
    const isAge = exists && req.file_path.endsWith('.age');
    const algorithm = isAge ? 'age' : exists ? null : null;
    let refusal: string | null = null;
    if (!exists) refusal = 'Fichier introuvable';
    else if (!algorithm) refusal = 'Format non reconnu (age ou openssl attendu) — NON DISPONIBLE';
    else refusal = 'AUCUNE CLÉ AUTORISÉE dans le coffre pour ce fichier — déchiffrement refusé';
    return {
      file_path: req.file_path,
      file_size_bytes: null,
      algorithm,
      destination_path: req.destination_path,
      key_reference_present: false,
      is_confirmable: false,
      refusal_reason: refusal,
    };
  }

  private fileExistsInMock(path: string): boolean {
    // The mock tracks a tiny set of declared paths for UI testing only.
    return path.endsWith('.age');
  }

  async requestAuthorizedDecryptDraft(): Promise<ConfirmationDraft> {
    throw new Error('AUCUNE CLÉ AUTORISÉE dans le coffre — déchiffrement refusé (mock)');
  }

  async confirmAuthorizedDecrypt(): Promise<DecryptResult> {
    return {
      success: false,
      output_path: null,
      refusal_reason: 'Déchiffrement refusé : aucune clé autorisée dans le coffre (mock)',
    };
  }

  async probeCreateServices(): Promise<ServiceStatus[]> {
    return [
      {
        kind: 'comfy_ui',
        endpoint: 'http://127.0.0.1:8188',
        available: false,
        detail: 'NON DISPONIBLE (mock) — ComfyUI non détecté',
      },
    ];
  }

  async generateImageViaComfyui(_req?: ImageGenerationRequest): Promise<ImageGenerationResult> {
    return {
      success: false,
      job_id: null,
      refusal_reason: 'NON DISPONIBLE (mock) — ComfyUI non détecté, aucune génération simulée',
    };
  }

  async dreamSeed(prompt: string): Promise<DreamEntry> {
    // Deterministic local dream — same contract as the Rust side.
    const motifs = ['cuivre patiné', 'brume lente', 'racines de bronze', 'aube terreuse', 'mousses électriques', 'sable magnétique', 'pluie tiède', 'lichens lumineux'];
    let acc = 7;
    for (const ch of prompt) {
      acc = ((acc * 31) + ch.codePointAt(0)!) >>> 0;
    }
    const m1 = motifs[acc % motifs.length];
    const m2 = motifs[Math.floor(acc / 13) % motifs.length];
    return {
      id: `reve-${acc.toString(16).padStart(16, '0')}`,
      seed_prompt: `${prompt}, ${m1}, ${m2}`,
      created_at: new Date().toISOString(),
      status: 'reve',
    };
  }

  async probeVoice(): Promise<VoiceStatus> {
    return {
      tts_available: false,
      stt_available: false,
      detail: 'NON DISPONIBLE (mock) : aucun serveur vocal local détecté',
    };
  }

  async runSecureTerminal(program: string, _args: string[]) {
    // Mock fail-closed : le terminal n'exécute rien hors environnement réel.
    return {
      allowed: false,
      exit_success: false,
      stdout: '',
      refusal_reason: `REFUS : terminal sécurisé indisponible en mode mock ('${program}' non exécuté)`,
    };
  }

  async listSkillsRegistry(): Promise<SkillSummary[]> {
    // Mock : registry indisponible hors build réel (pas de faux contenu).
    throw new Error('NON DISPONIBLE : dossier skills/ introuvable (mock)');
  }

  async githubRepoStatus(path: string): Promise<GitRepoStatus> {
    // Mock fail-closed : pas de faux état git.
    return {
      path,
      branch: null,
      ahead: null,
      behind: null,
      is_repo: false,
    };
  }

  async mailConfigStatus(): Promise<MailConfigStatus> {
    return {
      config_found: false,
      imap_host: null,
      smtp_host: null,
      secret_backend: null,
      detail: 'NON DISPONIBLE (mock) : aucune configuration mail locale détectée',
    };
  }

  async deployInventory(): Promise<DeployInventory> {
    return {
      artifacts: [],
      fleet_targets: [],
      source: 'mock-scan',
      collected_at: new Date().toISOString(),
      deploy_implemented: false,
    };
  }

  async collectSensorsReport(): Promise<SensorsReport> {
    return {
      source: 'mock-sensors',
      collected_at: new Date().toISOString(),
      capture_devices: [],
      input_devices_count: null,
      battery_present: false,
      battery_percent: null,
      world_reachable: false,
      world_detail: 'NON DISPONIBLE (mock)',
    };
  }

  async autopilotPlan(goal: string): Promise<AutopilotPlan> {
    return {
      goal,
      created_at: new Date().toISOString(),
      steps: [
        { index: 1, kind: 'telemetry_read', description: "Relever l'état système et réseau local", status: 'propose' },
        { index: 2, kind: 'local_search', description: "Rédiger le rapport d'exécution local", status: 'propose' },
      ],
      needs_confirmation_count: 0,
    };
  }

  async codeGraphScan(): Promise<CodeSymbol[]> {
    throw new Error('NON DISPONIBLE : racine de crates introuvable (mock)');
  }

  async studio3dReport() {
    return { uprojects: [], mesh_exports: [], editor_bridge_implemented: false };
  }

  async listPluginsRegistry(): Promise<{ name: string; version: string; description: string; author: string | null; license: string | null; permissions: string[]; entry: string; tools: string[]; executable_in_rust_runtime: boolean }[]> {
    // Mock fail-closed : aucun faux manifest.
    throw new Error('NON DISPONIBLE : dossier plugins/ introuvable (mock)');
  }

  private mockActionDigest(action: NetworkConnectionAction, target: NetworkConnectionTarget): string {
    return `net0_mock_${action}_${target.target_id}_${target.target_kind}`;
  }

  async getNetworkConnectionCapabilities(): Promise<NetworkConnectionCapabilities> {
    if (this.customNetworkConnectionCapabilities) {
      return this.customNetworkConnectionCapabilities;
    }
    return {
      platform: 'mock-headless',
      support_level: 'not_supported',
      wifi_connect: false,
      wifi_disconnect: false,
      ethernet_connect: false,
      ethernet_disconnect: false,
      bluetooth_pair: false,
      bluetooth_unpair: false,
      bluetooth_connect: false,
      bluetooth_disconnect: false,
      unavailable_reason: 'Environnement mock headless — aucune mutation réseau simulée',
    };
  }

  async previewNetworkConnection(
    action: NetworkConnectionAction,
    target: NetworkConnectionTarget
  ): Promise<NetworkConnectionPreview> {
    const caps = await this.getNetworkConnectionCapabilities();
    const supported = Boolean(caps[action as keyof NetworkConnectionCapabilities]);
    const permissionGranted = supported && caps.support_level !== 'not_supported';
    const actionDigest = this.mockActionDigest(action, target);

    const preview: NetworkConnectionPreview = {
      action,
      target,
      description: `Prévisualisation mock: ${action} sur ${target.display_name}`,
      action_digest: actionDigest,
      is_supported: supported,
      permission_granted: permissionGranted,
      permission_detail: permissionGranted ? null : caps.unavailable_reason,
      is_confirmable: supported && permissionGranted,
      credential_ref:
        action === 'wifi_connect' && supported
          ? { store_id: 'gaia-network-wifi', key_id: `wifi:${target.target_id}` }
          : null,
      risk_summary: permissionGranted
        ? 'Opération réseau locale nécessitant confirmation Trust=0'
        : 'Action non confirmable dans cet environnement',
    };

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'gaia-network',
      action: preview.is_confirmable ? 'network_connection_preview' : 'network_connection_unsupported',
      outcome: preview.is_confirmable ? 'allowed' : 'denied',
      message_digest: actionDigest,
      details: { action, target_id: target.target_id },
    });

    return preview;
  }

  async requestNetworkConnectionDraft(
    req: NetworkConnectionDraftRequest
  ): Promise<NetworkConnectionDraft> {
    const expected = this.mockActionDigest(req.action, req.target);
    if (expected !== req.action_digest) {
      throw new Error('Action digest mismatch');
    }

    const caps = await this.getNetworkConnectionCapabilities();
    if (caps.support_level === 'not_supported') {
      throw new Error('Action not supported on this platform');
    }

    const token = `nettrust0_mock_${Math.random().toString(36).substring(2, 12)}`;
    const now = new Date().toISOString();
    const draft: NetworkConnectionDraft = {
      token,
      action: req.action,
      target: req.target,
      action_digest: req.action_digest,
      description: `Confirmer ${req.action} sur ${req.target.display_name}`,
      created_at: now,
      expires_at: new Date(Date.now() + 60000).toISOString(),
    };
    this.networkConnectionDrafts[token] = draft;

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: now,
      conversation_id: null,
      provider: 'gaia-network',
      action: 'network_connection_draft_issued',
      outcome: 'pending',
      message_digest: req.action_digest,
      details: { action: req.action, target_id: req.target.target_id },
    });

    return draft;
  }

  async confirmNetworkConnection(
    decision: NetworkConnectionDecision
  ): Promise<NetworkConnectionResult> {
    if (this.consumedNetworkTokens.has(decision.token)) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: null,
        provider: 'gaia-network',
        action: 'network_connection_token_replay_rejected',
        outcome: 'denied',
        message_digest: decision.action_digest,
        details: { reason: 'token_replay' },
      });
      throw new Error('Token not found or already consumed');
    }

    const draft = this.networkConnectionDrafts[decision.token];
    if (!draft) {
      throw new Error('Token not found or already consumed');
    }

    if (
      draft.action !== decision.action ||
      draft.target.target_id !== decision.target.target_id ||
      draft.action_digest !== decision.action_digest
    ) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: null,
        provider: 'gaia-network',
        action: 'network_connection_target_mismatch_rejected',
        outcome: 'denied',
        message_digest: decision.action_digest,
        details: { reason: 'target_or_action_mismatch' },
      });
      throw new Error('Target or action mismatch');
    }

    this.consumedNetworkTokens.add(decision.token);
    delete this.networkConnectionDrafts[decision.token];

    if (!decision.confirmed) {
      this.auditLogs.unshift({
        id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
        timestamp: new Date().toISOString(),
        conversation_id: null,
        provider: 'gaia-network',
        action: 'network_connection_denied',
        outcome: 'denied',
        message_digest: decision.action_digest,
        details: { reason: 'user_denied' },
      });
      return {
        success: false,
        action: decision.action,
        target: decision.target,
        message: 'Opération refusée par l\'utilisateur',
        audit_outcome: 'denied',
      };
    }

    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'gaia-network',
      action: 'network_connection_executed',
      outcome: 'allowed',
      message_digest: decision.action_digest,
      details: { action: decision.action, target_id: decision.target.target_id },
    });

    return {
      success: true,
      action: decision.action,
      target: decision.target,
      message: 'Opération réseau mock exécutée avec succès',
      audit_outcome: 'allowed',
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

  private logProductivityAudit(
    action: AuditEntry['action'],
    entityType: string,
    entityId: string
  ) {
    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'local',
      action,
      outcome: 'allowed',
      message_digest: null,
      details: { entity_type: entityType, entity_id: entityId },
    });
  }

  async createNote(input: CreateNoteInput): Promise<Note> {
    const now = new Date().toISOString();
    const note: Note = {
      id: `note_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`,
      title: input.title,
      content: input.content,
      tags: input.tags ?? [],
      archived: false,
      created_at: now,
      updated_at: now,
    };
    this.notes.unshift(note);
    this.logProductivityAudit('productivity_create', 'note', note.id);
    return note;
  }

  async getNote(id: string): Promise<Note | null> {
    return this.notes.find(n => n.id === id) ?? null;
  }

  async updateNote(id: string, input: UpdateNoteInput): Promise<Note> {
    const note = this.notes.find(n => n.id === id);
    if (!note) throw new Error(`Note not found: ${id}`);
    if (input.title !== undefined) note.title = input.title;
    if (input.content !== undefined) note.content = input.content;
    if (input.tags !== undefined) note.tags = input.tags;
    note.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_update', 'note', note.id);
    return note;
  }

  async archiveNote(id: string): Promise<Note> {
    const note = this.notes.find(n => n.id === id);
    if (!note) throw new Error(`Note not found: ${id}`);
    note.archived = true;
    note.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_archive', 'note', note.id);
    return note;
  }

  async unarchiveNote(id: string): Promise<Note> {
    const note = this.notes.find(n => n.id === id);
    if (!note) throw new Error(`Note not found: ${id}`);
    note.archived = false;
    note.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_unarchive', 'note', note.id);
    return note;
  }

  async listNotes(includeArchived = false): Promise<Note[]> {
    return this.notes.filter(n => includeArchived || !n.archived);
  }

  async searchNotes(query: string, includeArchived = false): Promise<Note[]> {
    const q = query.toLowerCase();
    return this.notes.filter(
      n =>
        (includeArchived || !n.archived) &&
        (n.title.toLowerCase().includes(q) || n.content.toLowerCase().includes(q))
    );
  }

  async createContact(input: CreateContactInput): Promise<Contact> {
    const now = new Date().toISOString();
    const contact: Contact = {
      id: `contact_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`,
      name: input.name,
      email: input.email ?? null,
      phone: input.phone ?? null,
      company: input.company ?? null,
      notes: input.notes ?? null,
      tags: input.tags ?? [],
      archived: false,
      created_at: now,
      updated_at: now,
    };
    this.contacts.unshift(contact);
    this.logProductivityAudit('productivity_create', 'contact', contact.id);
    return contact;
  }

  async getContact(id: string): Promise<Contact | null> {
    return this.contacts.find(c => c.id === id) ?? null;
  }

  async updateContact(id: string, input: UpdateContactInput): Promise<Contact> {
    const contact = this.contacts.find(c => c.id === id);
    if (!contact) throw new Error(`Contact not found: ${id}`);
    if (input.name !== undefined) contact.name = input.name;
    if (input.email !== undefined) contact.email = input.email;
    if (input.phone !== undefined) contact.phone = input.phone;
    if (input.company !== undefined) contact.company = input.company;
    if (input.notes !== undefined) contact.notes = input.notes;
    if (input.tags !== undefined) contact.tags = input.tags;
    contact.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_update', 'contact', contact.id);
    return contact;
  }

  async archiveContact(id: string): Promise<Contact> {
    const contact = this.contacts.find(c => c.id === id);
    if (!contact) throw new Error(`Contact not found: ${id}`);
    contact.archived = true;
    contact.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_archive', 'contact', contact.id);
    return contact;
  }

  async unarchiveContact(id: string): Promise<Contact> {
    const contact = this.contacts.find(c => c.id === id);
    if (!contact) throw new Error(`Contact not found: ${id}`);
    contact.archived = false;
    contact.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_unarchive', 'contact', contact.id);
    return contact;
  }

  async listContacts(includeArchived = false): Promise<Contact[]> {
    return this.contacts.filter(c => includeArchived || !c.archived);
  }

  async searchContacts(query: string, includeArchived = false): Promise<Contact[]> {
    const q = query.toLowerCase();
    return this.contacts.filter(
      c =>
        (includeArchived || !c.archived) &&
        (c.name.toLowerCase().includes(q) ||
          (c.email?.toLowerCase().includes(q) ?? false) ||
          (c.company?.toLowerCase().includes(q) ?? false))
    );
  }

  async createEvent(input: CreateEventInput): Promise<AgendaEvent> {
    const now = new Date().toISOString();
    const event: AgendaEvent = {
      id: `event_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`,
      title: input.title,
      description: input.description ?? null,
      location: input.location ?? null,
      start_time: input.start_time,
      end_time: input.end_time ?? null,
      all_day: input.all_day ?? false,
      tags: input.tags ?? [],
      archived: false,
      created_at: now,
      updated_at: now,
    };
    this.events.unshift(event);
    this.logProductivityAudit('productivity_create', 'event', event.id);
    return event;
  }

  async getEvent(id: string): Promise<AgendaEvent | null> {
    return this.events.find(e => e.id === id) ?? null;
  }

  async updateEvent(id: string, input: UpdateEventInput): Promise<AgendaEvent> {
    const event = this.events.find(e => e.id === id);
    if (!event) throw new Error(`Event not found: ${id}`);
    if (input.title !== undefined) event.title = input.title;
    if (input.description !== undefined) event.description = input.description;
    if (input.location !== undefined) event.location = input.location;
    if (input.start_time !== undefined) event.start_time = input.start_time;
    if (input.end_time !== undefined) event.end_time = input.end_time;
    if (input.all_day !== undefined) event.all_day = input.all_day;
    if (input.tags !== undefined) event.tags = input.tags;
    event.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_update', 'event', event.id);
    return event;
  }

  async archiveEvent(id: string): Promise<AgendaEvent> {
    const event = this.events.find(e => e.id === id);
    if (!event) throw new Error(`Event not found: ${id}`);
    event.archived = true;
    event.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_archive', 'event', event.id);
    return event;
  }

  async unarchiveEvent(id: string): Promise<AgendaEvent> {
    const event = this.events.find(e => e.id === id);
    if (!event) throw new Error(`Event not found: ${id}`);
    event.archived = false;
    event.updated_at = new Date().toISOString();
    this.logProductivityAudit('productivity_unarchive', 'event', event.id);
    return event;
  }

  async listEvents(includeArchived = false): Promise<AgendaEvent[]> {
    return this.events.filter(e => includeArchived || !e.archived);
  }

  async searchEvents(query: string, includeArchived = false): Promise<AgendaEvent[]> {
    const q = query.toLowerCase();
    return this.events.filter(
      e =>
        (includeArchived || !e.archived) &&
        (e.title.toLowerCase().includes(q) ||
          (e.description?.toLowerCase().includes(q) ?? false) ||
          (e.location?.toLowerCase().includes(q) ?? false))
    );
  }

  private logKnowledgeAudit(
    action: AuditEntry['action'],
    entityId: string,
    extra?: Record<string, string>
  ) {
    this.auditLogs.unshift({
      id: `audit_${Date.now()}_${Math.random().toString(36).substring(2, 6)}`,
      timestamp: new Date().toISOString(),
      conversation_id: null,
      provider: 'local',
      action,
      outcome: 'allowed',
      message_digest: null,
      details: { entity_type: 'knowledge', entity_id: entityId, ...extra },
    });
  }

  private seedDefaultIndexedFiles(workspaceId: string) {
    this.seedIndexedFile(workspaceId, 'readme.md', '# Project Readme\n\nLocal documentation for Gaia workspace.');
    this.seedIndexedFile(workspaceId, 'notes.txt', 'Meeting notes and local references.');
  }

  seedIndexedFile(workspaceId: string, fileName: string, content: string): IndexedFile {
    const relativePath = fileName;
    const extension = fileName.includes('.') ? fileName.split('.').pop() ?? null : null;
    const file: IndexedFile = {
      id: `file_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`,
      workspace_id: workspaceId,
      relative_path: relativePath,
      file_name: fileName,
      extension,
      size_bytes: content.length,
      indexed_at: new Date().toISOString(),
    };
    if (!this.indexedFilesByWorkspace[workspaceId]) {
      this.indexedFilesByWorkspace[workspaceId] = [];
    }
    this.indexedFilesByWorkspace[workspaceId].push(file);
    this.fileContentsById[file.id] = content;
    return file;
  }

  async registerWorkspace(path: string, label?: string | null): Promise<Workspace> {
    const workspace: Workspace = {
      id: `ws_${Date.now()}_${Math.random().toString(36).substring(2, 7)}`,
      root_path: path,
      label: label ?? null,
      registered_at: new Date().toISOString(),
    };
    this.workspaces.push(workspace);
    this.indexedFilesByWorkspace[workspace.id] = [];
    this.logKnowledgeAudit('knowledge_workspace_register', workspace.id);
    return workspace;
  }

  async listWorkspaces(): Promise<Workspace[]> {
    return [...this.workspaces];
  }

  async indexWorkspace(workspaceId: string): Promise<IndexSummary> {
    const files = this.indexedFilesByWorkspace[workspaceId] ?? [];
    if (files.length === 0) {
      this.seedDefaultIndexedFiles(workspaceId);
    }
    const indexed = this.indexedFilesByWorkspace[workspaceId] ?? [];
    const summary: IndexSummary = {
      workspace_id: workspaceId,
      files_indexed: indexed.length,
      files_skipped: 0,
      bytes_indexed: indexed.reduce((sum, f) => sum + f.size_bytes, 0),
    };
    this.indexSummaries[workspaceId] = summary;
    this.logKnowledgeAudit('knowledge_index', workspaceId, {
      files_indexed: String(summary.files_indexed),
    });
    return summary;
  }

  async indexWorkspaceFile(workspaceId: string, relativePath: string): Promise<IndexedFileContent> {
    const content = `Indexed content for ${relativePath}`;
    const fileName = relativePath.split('/').pop() ?? relativePath;
    const file = this.seedIndexedFile(workspaceId, fileName, content);
    this.logKnowledgeAudit('knowledge_index', file.id, { relative_path: relativePath });
    return { ...file, content };
  }

  async listIndexedFiles(workspaceId: string): Promise<IndexedFile[]> {
    return [...(this.indexedFilesByWorkspace[workspaceId] ?? [])];
  }

  async getIndexedFile(workspaceId: string, fileId: string): Promise<IndexedFileContent | null> {
    const file = (this.indexedFilesByWorkspace[workspaceId] ?? []).find(f => f.id === fileId);
    if (!file) return null;
    return { ...file, content: this.fileContentsById[fileId] ?? '' };
  }

  async searchKnowledge(query: string, workspaceId?: string | null): Promise<SearchResult[]> {
    const q = query.toLowerCase();
    const results: SearchResult[] = [];
    const workspaces = workspaceId
      ? this.workspaces.filter(w => w.id === workspaceId)
      : this.workspaces;

    for (const ws of workspaces) {
      const files = this.indexedFilesByWorkspace[ws.id] ?? [];
      for (const file of files) {
        const content = this.fileContentsById[file.id] ?? '';
        if (
          file.file_name.toLowerCase().includes(q) ||
          file.relative_path.toLowerCase().includes(q) ||
          content.toLowerCase().includes(q)
        ) {
          const idx = content.toLowerCase().indexOf(q);
          const snippet =
            idx >= 0
              ? content.slice(Math.max(0, idx - 10), idx + q.length + 20)
              : file.file_name;
          results.push({
            file_id: file.id,
            workspace_id: ws.id,
            relative_path: file.relative_path,
            file_name: file.file_name,
            snippet,
            rank: 1.0,
          });
        }
      }
    }

    this.logKnowledgeAudit('knowledge_search', 'search', { query_length: String(query.length) });
    return results.sort((a, b) => b.rank - a.rank);
  }

  getIndexSummary(workspaceId: string): IndexSummary | null {
    return this.indexSummaries[workspaceId] ?? null;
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

  async getLocalTelemetry(): Promise<LocalTelemetry> {
    const invoke = await this.getInvoke();
    return invoke<LocalTelemetry>('get_local_telemetry');
  }

  async getSystemTelemetry(): Promise<SystemTelemetrySummary> {
    const invoke = await this.getInvoke();
    return invoke<SystemTelemetrySummary>('get_system_telemetry');
  }

  async getSystemSnapshot(): Promise<SystemSnapshot> {
    const invoke = await this.getInvoke();
    return invoke<SystemSnapshot>('get_system_snapshot');
  }

  async runLocalDiagnostic(): Promise<HealthDiagnostic> {
    const invoke = await this.getInvoke();
    return invoke<HealthDiagnostic>('run_local_diagnostic');
  }

  async getNetworkTelemetry(): Promise<NetworkTelemetrySummary> {
    const invoke = await this.getInvoke();
    return invoke<NetworkTelemetrySummary>('get_network_telemetry');
  }

  async getNetworkSnapshot(): Promise<NetworkSnapshot> {
    const invoke = await this.getInvoke();
    return invoke<NetworkSnapshot>('get_network_snapshot');
  }

  async runNetworkDiagnostic(): Promise<NetworkHealthDiagnostic> {
    const invoke = await this.getInvoke();
    return invoke<NetworkHealthDiagnostic>('run_network_diagnostic');
  }

  async runDeepDiagnostic(): Promise<DeepDiagnosticReport> {
    const invoke = await this.getInvoke();
    return invoke<DeepDiagnosticReport>('run_deep_network_diagnostic');
  }

  async previewAuthorizedDecrypt(req: DecryptPreviewRequest): Promise<DecryptPreview> {
    const invoke = await this.getInvoke();
    return invoke<DecryptPreview>('preview_authorized_decrypt', { request: req });
  }

  async requestAuthorizedDecryptDraft(conversationId: string, req: DecryptPreviewRequest): Promise<ConfirmationDraft> {
    const invoke = await this.getInvoke();
    return invoke<ConfirmationDraft>('request_authorized_decrypt_draft', { conversationId, request: req });
  }

  async confirmAuthorizedDecrypt(decision: ConfirmationDecision, req: DecryptPreviewRequest): Promise<DecryptResult> {
    const invoke = await this.getInvoke();
    return invoke<DecryptResult>('confirm_authorized_decrypt', { decision, request: req });
  }

  async probeCreateServices(): Promise<ServiceStatus[]> {
    const invoke = await this.getInvoke();
    return invoke<ServiceStatus[]>('probe_create_services');
  }

  async generateImageViaComfyui(req: ImageGenerationRequest): Promise<ImageGenerationResult> {
    const invoke = await this.getInvoke();
    return invoke<ImageGenerationResult>('generate_image_via_comfyui', { request: req });
  }

  async dreamSeed(prompt: string): Promise<DreamEntry> {
    const invoke = await this.getInvoke();
    return invoke<DreamEntry>('dream_seed', { prompt });
  }

  async probeVoice(): Promise<VoiceStatus> {
    const invoke = await this.getInvoke();
    return invoke<VoiceStatus>('probe_voice_services');
  }

  async runSecureTerminal(program: string, args: string[]) {
    const invoke = await this.getInvoke();
    return invoke('run_secure_terminal_command', {
      command: { program, args },
    }) as Promise<{ allowed: boolean; exit_success: boolean; stdout: string; refusal_reason: string | null }>;
  }

  async listSkillsRegistry(): Promise<SkillSummary[]> {
    const invoke = await this.getInvoke();
    return invoke<SkillSummary[]>('list_skills_registry');
  }

  async githubRepoStatus(path: string): Promise<GitRepoStatus> {
    const invoke = await this.getInvoke();
    return invoke<GitRepoStatus>('github_repo_status', { path });
  }

  async mailConfigStatus(): Promise<MailConfigStatus> {
    const invoke = await this.getInvoke();
    return invoke<MailConfigStatus>('mail_config_status');
  }

  async deployInventory(): Promise<DeployInventory> {
    const invoke = await this.getInvoke();
    return invoke<DeployInventory>('deploy_inventory');
  }

  async collectSensorsReport(): Promise<SensorsReport> {
    const invoke = await this.getInvoke();
    return invoke<SensorsReport>('collect_sensors_report');
  }

  async autopilotPlan(goal: string): Promise<AutopilotPlan> {
    const invoke = await this.getInvoke();
    return invoke<AutopilotPlan>('autopilot_plan', { goal });
  }

  async codeGraphScan(): Promise<CodeSymbol[]> {
    const invoke = await this.getInvoke();
    return invoke<CodeSymbol[]>('code_graph_scan');
  }

  async studio3dReport() {
    const invoke = await this.getInvoke();
    return invoke<{ uprojects: { name: string; path: string }[]; mesh_exports: { path: string; format: string; size_mb: number | null }[]; editor_bridge_implemented: boolean }>('studio3d_report');
  }

  async listPluginsRegistry() {
    const invoke = await this.getInvoke();
    return invoke<{ name: string; version: string; description: string; author: string | null; license: string | null; permissions: string[]; entry: string; tools: string[]; executable_in_rust_runtime: boolean }[]>('list_plugins_registry');
  }

  async getNetworkConnectionCapabilities(): Promise<NetworkConnectionCapabilities> {
    const invoke = await this.getInvoke();
    return invoke<NetworkConnectionCapabilities>('get_network_connection_capabilities');
  }

  async previewNetworkConnection(
    action: NetworkConnectionAction,
    target: NetworkConnectionTarget
  ): Promise<NetworkConnectionPreview> {
    const invoke = await this.getInvoke();
    return invoke<NetworkConnectionPreview>('preview_network_connection', { action, target });
  }

  async requestNetworkConnectionDraft(
    req: NetworkConnectionDraftRequest
  ): Promise<NetworkConnectionDraft> {
    const invoke = await this.getInvoke();
    return invoke<NetworkConnectionDraft>('request_network_connection_draft', { req });
  }

  async confirmNetworkConnection(
    decision: NetworkConnectionDecision
  ): Promise<NetworkConnectionResult> {
    const invoke = await this.getInvoke();
    return invoke<NetworkConnectionResult>('confirm_network_connection', { decision });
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

  async createNote(input: CreateNoteInput): Promise<Note> {
    const invoke = await this.getInvoke();
    return invoke<Note>('create_note', { input });
  }

  async getNote(id: string): Promise<Note | null> {
    const invoke = await this.getInvoke();
    return invoke<Note | null>('get_note', { id });
  }

  async updateNote(id: string, input: UpdateNoteInput): Promise<Note> {
    const invoke = await this.getInvoke();
    return invoke<Note>('update_note', { id, input });
  }

  async archiveNote(id: string): Promise<Note> {
    const invoke = await this.getInvoke();
    return invoke<Note>('archive_note', { id });
  }

  async unarchiveNote(id: string): Promise<Note> {
    const invoke = await this.getInvoke();
    return invoke<Note>('unarchive_note', { id });
  }

  async listNotes(includeArchived?: boolean): Promise<Note[]> {
    const invoke = await this.getInvoke();
    return invoke<Note[]>('list_notes', { includeArchived });
  }

  async searchNotes(query: string, includeArchived?: boolean): Promise<Note[]> {
    const invoke = await this.getInvoke();
    return invoke<Note[]>('search_notes', { query, includeArchived });
  }

  async createContact(input: CreateContactInput): Promise<Contact> {
    const invoke = await this.getInvoke();
    return invoke<Contact>('create_contact', { input });
  }

  async getContact(id: string): Promise<Contact | null> {
    const invoke = await this.getInvoke();
    return invoke<Contact | null>('get_contact', { id });
  }

  async updateContact(id: string, input: UpdateContactInput): Promise<Contact> {
    const invoke = await this.getInvoke();
    return invoke<Contact>('update_contact', { id, input });
  }

  async archiveContact(id: string): Promise<Contact> {
    const invoke = await this.getInvoke();
    return invoke<Contact>('archive_contact', { id });
  }

  async unarchiveContact(id: string): Promise<Contact> {
    const invoke = await this.getInvoke();
    return invoke<Contact>('unarchive_contact', { id });
  }

  async listContacts(includeArchived?: boolean): Promise<Contact[]> {
    const invoke = await this.getInvoke();
    return invoke<Contact[]>('list_contacts', { includeArchived });
  }

  async searchContacts(query: string, includeArchived?: boolean): Promise<Contact[]> {
    const invoke = await this.getInvoke();
    return invoke<Contact[]>('search_contacts', { query, includeArchived });
  }

  async createEvent(input: CreateEventInput): Promise<AgendaEvent> {
    const invoke = await this.getInvoke();
    return invoke<AgendaEvent>('create_event', { input });
  }

  async getEvent(id: string): Promise<AgendaEvent | null> {
    const invoke = await this.getInvoke();
    return invoke<AgendaEvent | null>('get_event', { id });
  }

  async updateEvent(id: string, input: UpdateEventInput): Promise<AgendaEvent> {
    const invoke = await this.getInvoke();
    return invoke<AgendaEvent>('update_event', { id, input });
  }

  async archiveEvent(id: string): Promise<AgendaEvent> {
    const invoke = await this.getInvoke();
    return invoke<AgendaEvent>('archive_event', { id });
  }

  async unarchiveEvent(id: string): Promise<AgendaEvent> {
    const invoke = await this.getInvoke();
    return invoke<AgendaEvent>('unarchive_event', { id });
  }

  async listEvents(includeArchived?: boolean): Promise<AgendaEvent[]> {
    const invoke = await this.getInvoke();
    return invoke<AgendaEvent[]>('list_events', { includeArchived });
  }

  async searchEvents(query: string, includeArchived?: boolean): Promise<AgendaEvent[]> {
    const invoke = await this.getInvoke();
    return invoke<AgendaEvent[]>('search_events', { query, includeArchived });
  }

  async registerWorkspace(path: string, label?: string | null): Promise<Workspace> {
    const invoke = await this.getInvoke();
    return invoke<Workspace>('register_workspace', { path, label });
  }

  async listWorkspaces(): Promise<Workspace[]> {
    const invoke = await this.getInvoke();
    return invoke<Workspace[]>('list_workspaces');
  }

  async indexWorkspace(workspaceId: string): Promise<IndexSummary> {
    const invoke = await this.getInvoke();
    return invoke<IndexSummary>('index_workspace', { workspaceId });
  }

  async indexWorkspaceFile(workspaceId: string, relativePath: string): Promise<IndexedFileContent> {
    const invoke = await this.getInvoke();
    return invoke<IndexedFileContent>('index_workspace_file', { workspaceId, relativePath });
  }

  async listIndexedFiles(workspaceId: string): Promise<IndexedFile[]> {
    const invoke = await this.getInvoke();
    return invoke<IndexedFile[]>('list_indexed_files', { workspaceId });
  }

  async getIndexedFile(workspaceId: string, fileId: string): Promise<IndexedFileContent | null> {
    const invoke = await this.getInvoke();
    return invoke<IndexedFileContent | null>('get_indexed_file', { workspaceId, fileId });
  }

  async searchKnowledge(query: string, workspaceId?: string | null): Promise<SearchResult[]> {
    const invoke = await this.getInvoke();
    return invoke<SearchResult[]>('search_knowledge', { query, workspaceId });
  }
}

// Global active backend singleton
// Mode par défaut hors-Tauri : MESH (Ollama réel sur le LAN) pour le chat,
// mock pour tout ce qui nécessite le runtime Rust natif (SQLite isolé etc.).
import { MeshOllamaBackend } from './mesh';

/** Adapter générique : mesh pour les méthodes branchées, mock pour le reste. */
function makeMeshAdapter(): TauriBackend {
  const mesh = new MeshOllamaBackend();
  const mock = new MockTauriBackend();
  const meshMethods = new Set([
    'getAppInfo', 'getLocalTelemetry', 'getSystemTelemetry',
    'listProvidersStatus', 'sendChatMessage',
  ]);
  return new Proxy(mock, {
    get(target, prop: string) {
      if (meshMethods.has(prop)) {
        return (...args: unknown[]) => {
          const fn = (mesh as unknown as Record<string, (...a: unknown[]) => Promise<unknown>>)[prop];
          if (typeof fn === 'function') return fn.apply(mesh, args);
          return Promise.reject(new Error(`mesh: ${prop} non branchée`));
        };
      }
      const v = (target as unknown as Record<string, unknown>)[prop];
      return typeof v === 'function' ? v.bind(target) : v;
    },
  }) as TauriBackend;
}

let activeBackend: TauriBackend =
  typeof window !== 'undefined' && (window as unknown as { __TAURI_INTERNALS__?: unknown }).__TAURI_INTERNALS__
    ? new RealTauriBackend()
    : makeMeshAdapter();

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
      : makeMeshAdapter();
}
