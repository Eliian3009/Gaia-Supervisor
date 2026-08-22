import { useCallback, useEffect, useState } from 'react';
import {
  DreamEntry,
  ImageGenerationResult,
  ServiceStatus,
  VoiceStatus,
} from '../../types';
import { getTauriBackend } from '../../services/tauri';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  ModuleCockpitLayout,
} from '../../components/industrial';

export interface ImagesStageProps {
  onAuditLogUpdated?: () => void;
}

export function ImagesStage({ onAuditLogUpdated }: ImagesStageProps) {
  const backend = getTauriBackend();
  const [services, setServices] = useState<ServiceStatus[] | null>(null);
  const [studio, setStudio] = useState<'images' | 'reves' | 'voix'>('images');
  const [voice, setVoice] = useState<VoiceStatus | null>(null);
  const [dreams, setDreams] = useState<DreamEntry[]>([]);
  const [dreamPrompt, setDreamPrompt] = useState('');
  const [prompt, setPrompt] = useState('');
  const [result, setResult] = useState<ImageGenerationResult | null>(null);
  const [busy, setBusy] = useState(false);

  const loadServices = useCallback(async () => {
    setBusy(true);
    try {
      const s = await backend.probeCreateServices();
      setServices(s);
      onAuditLogUpdated?.();
    } finally {
      setBusy(false);
    }
  }, [backend]);

  useEffect(() => {
    loadServices();
  }, [loadServices]);

  const loadVoice = useCallback(async () => {
    try {
      const v = await backend.probeVoice();
      setVoice(v);
      onAuditLogUpdated?.();
    } catch {
      setVoice({ tts_available: false, stt_available: false, detail: 'NON DISPONIBLE' });
    }
  }, [backend, onAuditLogUpdated]);

  const addDream = useCallback(async () => {
    if (!dreamPrompt.trim()) return;
    const d = await backend.dreamSeed(dreamPrompt.trim());
    setDreams(prev => [d, ...prev].slice(0, 20));
    setDreamPrompt('');
    onAuditLogUpdated?.();
  }, [backend, dreamPrompt, onAuditLogUpdated]);

  const comfyAvailable = services?.some(s => s.kind === 'comfy_ui' && s.available) ?? false;

  const doGenerate = async () => {
    setResult(null);
    if (!prompt.trim()) return;
    setBusy(true);
    try {
      const r = await backend.generateImageViaComfyui({
        prompt: prompt.trim(),
        width: 512,
        height: 512,
        steps: 20,
      });
      setResult(r);
      onAuditLogUpdated?.();
    } finally {
      setBusy(false);
    }
  };

  const controlRailItems = [
    {
      id: 'images',
      index: '01',
      icon: '🖼',
      label: 'STUDIO IMAGES (COMFYUI)',
      status: comfyAvailable ? 'DISPONIBLE' : 'NON DISPONIBLE',
      active: true,
      onClick: loadServices,
    },
    {
      id: 'reves',
      index: '02',
      icon: '🌙',
      label: 'RÊVES',
      status: 'LOCAL',
      active: false,
      onClick: () => setStudio('reves'),
    },
    {
      id: 'voix',
      index: '03',
      icon: '🎙',
      label: 'VOIX',
      status: voice?.tts_available || voice?.stt_available ? 'DISPONIBLE' : 'NON DISPONIBLE',
      active: false,
      onClick: () => {
        setStudio('voix');
        loadVoice();
      },
    },
    {
      id: 'studio3d',
      index: '04',
      icon: '🧊',
      label: '3D / UNREAL',
      status: 'NON MIGRÉ',
      active: false,
    },
  ];

  return (
    <div className="images-stage knowledge-stage" data-testid="images-stage">
      <IndustrialFrame
        testId="images-stage-frame"
        title="GAIA-OS · STUDIO IMAGES — COMFYUI LOCAL"
        subtitle="GÉNÉRATION LOCALE · AUCUNE SIMULATION · SERVICE SONDAVÉ EN TEMPS RÉEL"
        serialBadge="CREATE // IMG"
        statusText={busy ? 'MESURE...' : 'LOCAL'}
        ariaLabel="Studio d'images Gaia"
      >
        <ModuleCockpitLayout
          testId="images-stage-cockpit"
          ariaLabel="Cockpit Studio Images"
          leftRail={
            <aside className="knowledge-list-panel">
              <ControlRail testId="images-control-rail" title="CRÉATION" items={controlRailItems} />
            </aside>
          }
          centerCockpit={
            <CRTPanel testId="images-crt-panel" title="GÉNÉRATION D'IMAGES LOCALE">
              {studio === 'images' && (
              <>
              <section data-testid="images-service-section" aria-label="État du service ComfyUI">
                {(services ?? []).map(s => (
                  <div key={s.kind + s.endpoint} className="mono">
                    {s.kind === 'comfy_ui' ? 'COMFYUI' : s.kind.toUpperCase()} @ {s.endpoint} :{' '}
                    {s.available ? (
                      <span style={{ color: '#7fd48f' }}>DISPONIBLE</span>
                    ) : (
                      <strong data-testid="comfyui-unavailable">NON DISPONIBLE{s.detail ? ` — ${s.detail}` : ''}</strong>
                    )}
                  </div>
                ))}
              </section>

              <section aria-label="Formulaire de génération" style={{ marginTop: '1rem' }}>
                <label className="mono">
                  <span className="dim">PROMPT :</span>{' '}
                  <input
                    type="text"
                    data-testid="image-prompt-input"
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Décris l'image à générer localement..."
                    disabled={!comfyAvailable || busy}
                    style={{ width: '70%' }}
                  />
                </label>
                <button
                  type="button"
                  className="btn-action"
                  data-testid="image-generate-button"
                  onClick={doGenerate}
                  disabled={!comfyAvailable || busy || !prompt.trim()}
                  style={{ display: 'block', marginTop: '0.6rem' }}
                >
                  GÉNÉRER VIA COMFYUI LOCAL
                </button>
              </section>

              {result && !result.success && result.refusal_reason && (
                <div className="mono" role="alert" data-testid="image-refusal-banner" style={{ color: '#ff6b5e', marginTop: '0.8rem' }}>
                  🚫 {result.refusal_reason}
                </div>
              )}
              {result?.success && result.job_id && (
                <div className="mono" role="status" data-testid="image-job-banner" style={{ marginTop: '0.8rem' }}>
                  ✔ FILE D'ATTENTE COMFYUI : job {result.job_id} — l'image apparaîtra dans la sortie ComfyUI.
                </div>
              )}
              </>
              )}

              {studio === 'reves' && (
                <section aria-label="Studio Rêves" data-testid="reves-section">
                  <p className="mono text-dim">
                    Rêves locaux : variation onirique déterministe de ta graine, composée hors-ligne.
                  </p>
                  <label className="mono">
                    <span className="dim">GRAINE :</span>{' '}
                    <input
                      type="text"
                      data-testid="dream-prompt-input"
                      value={dreamPrompt}
                      onChange={(e) => setDreamPrompt(e.target.value)}
                      placeholder="ex: forêt, planète, terre après la pluie..."
                    />
                  </label>
                  <button
                    type="button"
                    className="btn-action"
                    data-testid="dream-seed-button"
                    onClick={addDream}
                    disabled={!dreamPrompt.trim()}
                    style={{ display: 'block', margin: '0.5rem 0' }}
                  >
                    RÊVER
                  </button>
                  {(dreams.length === 0) && (
                    <p className="mono text-dim">AUCUN RÊVE — entre une graine et lance RÊVER.</p>
                  )}
                  {dreams.map(d => (
                    <div key={d.id} className="mono" data-testid={`dream-${d.id}`}>
                      🌙 {d.seed_prompt}
                    </div>
                  ))}
                </section>
              )}

              {studio === 'voix' && (
                <section aria-label="Studio Voix" data-testid="voix-section">
                  <dl className="kv mono">
                    <dt>TTS LOCAL</dt>
                    <dd>{voice?.tts_available ? 'DISPONIBLE' : 'NON DISPONIBLE'}</dd>
                    <dt>STT LOCAL</dt>
                    <dd>{voice?.stt_available ? 'DISPONIBLE' : 'NON DISPONIBLE'}</dd>
                    <dt>MOTIF</dt>
                    <dd>{voice?.detail ?? '—'}</dd>
                  </dl>
                  {!voice && <p className="mono text-dim">Sonder les serveurs vocaux via le rail VOIX.</p>}
                </section>
              )}
            </CRTPanel>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
