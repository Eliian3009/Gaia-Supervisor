import { useCallback, useEffect, useState } from 'react';
import { ImageGenerationResult, ServiceStatus } from '../../types';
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
      status: 'NON MIGRÉ',
      active: false,
    },
    {
      id: 'voix',
      index: '03',
      icon: '🎙',
      label: 'VOIX',
      status: 'NON MIGRÉ',
      active: false,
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
            </CRTPanel>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
