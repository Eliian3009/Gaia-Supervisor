import { useCallback, useEffect, useState } from 'react';
import { SkillSummary } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import {
  IndustrialFrame,
  CRTPanel,
  ModuleCockpitLayout,
  ModuleInfoRail,
} from '../../components/industrial';

export interface SkillsStageProps {
  onAuditLogUpdated?: () => void;
}

export function SkillsStage({ onAuditLogUpdated }: SkillsStageProps) {
  const backend = getTauriBackend();
  const [skills, setSkills] = useState<SkillSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const loadSkills = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      const s = await backend.listSkillsRegistry();
      setSkills(s);
      onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }, [backend]);

  useEffect(() => {
    loadSkills();
  }, [loadSkills]);

  return (
    <div className="skills-stage knowledge-stage" data-testid="skills-stage">
      <IndustrialFrame
        testId="skills-stage-frame"
        title="GAIA-OS · REGISTRE DES SKILLS LOCAUX"
        subtitle="LECTURE SEULE · AUCUNE EXÉCUTION AUTOMATIQUE · TRUST=0"
        serialBadge="SKILLS // OFFLINE-READ"
        statusText={busy ? 'MESURE...' : 'LOCAL'}
        ariaLabel="Registre des skills"
      >
        <ModuleCockpitLayout
          testId="skills-stage-cockpit"
          ariaLabel="Cockpit Skills"
          leftRail={
            <ModuleInfoRail
              testId="skills-info-rail"
              title="REGISTRE SKILLS"
              status={busy ? 'LECTURE…' : skills ? 'À JOUR' : 'EN ATTENTE'}
              summary="Inventaire local des compétences embarquées. Aucun skill n'est exécuté depuis cet écran."
              facts={[
                { label: 'MODE', value: 'LECTURE SEULE' },
                { label: 'ENTRÉES', value: skills ? String(skills.length) : '—' },
              ]}
            />
          }
          centerCockpit={
            <CRTPanel testId="skills-crt-panel" title="SKILLS EMBARQUÉS">
              {error && (
                <p className="mono" role="alert" data-testid="skills-error">
                  🚫 {error}
                </p>
              )}
              {!error && skills && skills.length === 0 && (
                <p className="mono text-dim">AUCUN SKILL DÉTECTÉ</p>
              )}
              <ul data-testid="skills-list" className="module-record-list">
                {(skills ?? []).map(s => (
                  <li key={s.path} className="mono" data-testid={`skill-${s.name}`}>
                    <strong>{s.name}</strong>
                    {s.category && <span className="text-dim"> [{s.category}]</span>}
                    <br />
                    <span className="text-dim">{s.description || '—'}</span>
                  </li>
                ))}
              </ul>
            </CRTPanel>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
