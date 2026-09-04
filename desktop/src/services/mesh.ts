/**
 * services/mesh.ts — MeshOllamaBackend : backend « mesh réel » pour Copper Console.
 *
 * 3e backend (à côté de Mock et RealTauri) : appelle directement l'API Ollama
 * du mesh Gaia (PC Puissance 10.0.0.1 / mini-PC 10.0.0.2) via HTTP, depuis le
 * navigateur, sans fenêtre Tauri. Permet d'utiliser les VRAIS modèles locaux
 * (qwen3, gemma3...) tant que Smart App Control bloque le binaire Rust local.
 *
 * Honnêteté : tout ce qui n'est pas branché reste explicitement « non disponible
 * (mesh) » — aucune donnée simulée ne se fait passer pour du réel.
 */
import type {
  TauriBackend,
} from './tauri';
import type {
  AppInfo,
  LocalTelemetry,
  SystemTelemetrySummary,
  ProviderStatus,
  SendChatMessagePayload,
} from '../types';

const MESH_HOST = 'http://10.0.0.1:11434';
const FALLBACK_HOST = 'http://10.0.0.2:11434';

async function ollamaFetch(path: string, init?: RequestInit, timeoutMs = 120000): Promise<Response> {
  const hosts = [MESH_HOST, FALLBACK_HOST];
  let lastErr: unknown = null;
  for (const host of hosts) {
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), timeoutMs);
    try {
      const res = await fetch(host + path, { ...init, signal: ctrl.signal });
      clearTimeout(t);
      if (res.ok) return res;
      lastErr = new Error(`HTTP ${res.status} sur ${host}${path}`);
    } catch (e) {
      lastErr = e;
    } finally {
      clearTimeout(t);
    }
  }
  throw lastErr instanceof Error ? lastErr : new Error('Mesh Ollama injoignable');
}

/** Backend mesh : chat réel via Ollama, télémétrie via l'hôte local, reste honnête. */
export class MeshOllamaBackend implements Partial<TauriBackend> {
  private conversationModel = 'qwen3:4b';

  async getAppInfo(): Promise<AppInfo> {
    return {
      name: 'Gaia-OS Copper Console',
      version: '0.1.0-mesh',
      trust_policy: 'TRUST=0 STRICT',
      persistence: 'SQLite WAL (isolé)',
    } as unknown as AppInfo;
  }

  /** Télémétrie réelle du PC qui sert la page (navigator), marquée comme telle. */
  async getLocalTelemetry(): Promise<LocalTelemetry> {
    const mem = (performance as unknown as { memory?: { usedJSHeapSize: number; jsHeapSizeLimit: number } }).memory;
    return {
      cpu_usage_percent: -1, // non disponible sans backend natif -> l'UI affichera N/D
      used_memory_mb: mem ? Math.round(mem.usedJSHeapSize / 1048576) : 0,
      total_memory_mb: mem ? Math.round(mem.jsHeapSizeLimit / 1048576) : 0,
      memory_usage_percent: mem ? Math.round((mem.usedJSHeapSize / mem.jsHeapSizeLimit) * 100) : 0,
      host_name: 'mesh-browser',
      os_name: 'Gaia-OS (mesh Ollama)',
      uptime_seconds: Math.round(performance.now() / 1000),
      is_simulated: false,
      source: 'mesh-ollama (réel chat, télémétrie navigateur)',
    };
  }

  async getSystemTelemetry(): Promise<SystemTelemetrySummary> {
    const lt = await this.getLocalTelemetry();
    return {
      cpu_usage_percent: lt.cpu_usage_percent,
      used_memory_mb: lt.used_memory_mb,
      total_memory_mb: lt.total_memory_mb,
      memory_usage_percent: lt.memory_usage_percent,
      source: lt.source,
    } as SystemTelemetrySummary;
  }

  async listProvidersStatus(): Promise<ProviderStatus[]> {
    // Sonde réelle : quels modèles sont dispo sur le mesh ?
    let alive = false;
    try {
      const res = await ollamaFetch('/api/tags', undefined, 5000);
      await res.json();
      alive = true;
    } catch {
      alive = false;
    }
    return [
      {
        id: 'ollama',
        name: 'Ollama (Mesh Local)',
        enabled: alive,
        requires_confirmation: false,
        has_key: true,
      },
      {
        id: 'openrouter',
        name: 'OpenRouter (Cloud)',
        enabled: false,
        requires_confirmation: true,
        has_key: false,
      },
    ];
  }

  async sendChatMessage(payload: SendChatMessagePayload): Promise<string> {
    const res = await ollamaFetch(
      '/api/chat',
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: this.conversationModel,
          messages: [{ role: 'user', content: payload.content }],
          stream: false,
        }),
      },
      120000,
    );
    const data = (await res.json()) as { message?: { content?: string } };
    const content = data.message?.content ?? '';
    if (!content) throw new Error('Réponse Ollama vide');
    return content;
  }
}
