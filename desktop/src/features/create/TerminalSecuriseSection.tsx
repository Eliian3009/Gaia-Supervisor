import { useState } from 'react';
import { getTauriBackend } from '../../services/tauri';

interface TerminalLine {
  kind: 'cmd' | 'out' | 'refus';
  text: string;
}

export function TerminalSecuriseSection() {
  const backend = getTauriBackend();
  const [program, setProgram] = useState('');
  const [args, setArgs] = useState('');
  const [lines, setLines] = useState<TerminalLine[]>([]);
  const [busy, setBusy] = useState(false);

  const runCommand = async () => {
    if (!program.trim()) return;
    const argList = args.trim() ? args.trim().split(/\s+/) : [];
    setLines(prev => [...prev, { kind: 'cmd', text: `> ${program} ${argList.join(' ')}` }]);
    setBusy(true);
    try {
      const r = await backend.runSecureTerminal(program.trim(), argList);
      if (!r.allowed) {
        setLines(prev => [...prev, { kind: 'refus', text: r.refusal_reason ?? 'REFUS' }]);
      } else if (r.exit_success) {
        setLines(prev => [
          ...prev,
          ...r.stdout.split('\n').map(l => ({ kind: 'out' as const, text: l })),
        ]);
      } else {
        setLines(prev => [
          ...prev,
          { kind: 'refus', text: r.refusal_reason ?? 'Échec de la commande' },
        ]);
      }
    } catch (err) {
      setLines(prev => [
        ...prev,
        { kind: 'refus', text: String(err instanceof Error ? err.message : err) },
      ]);
    } finally {
      setBusy(false);
    }
  };

  return (
    <section data-testid="terminal-securise-section" aria-label="Terminal sécurisé">
      <h3 className="section-title mono">TERMINAL SÉCURISÉ (ALLOWLIST LECTURE SEULE)</h3>
      <p className="mono text-dim">
        Seules les commandes en lecture seule listées sont exécutées.
        Aucun shell intermédiaire : injection impossible par construction.
      </p>
      <div className="mono" style={{ display: 'grid', gap: '0.4rem' }}>
        <label>
          <span className="dim">PROGRAMME :</span>{' '}
          <input
            type="text"
            data-testid="terminal-program-input"
            value={program}
            onChange={(e) => setProgram(e.target.value)}
            placeholder="ipconfig, route, netsh, ping..."
            style={{ width: '50%' }}
          />
        </label>
        <label>
          <span className="dim">ARGUMENTS :</span>{' '}
          <input
            type="text"
            data-testid="terminal-args-input"
            value={args}
            onChange={(e) => setArgs(e.target.value)}
            placeholder="/all — séparés par espaces"
            style={{ width: '50%' }}
          />
        </label>
        <button
          type="button"
          className="btn-action"
          data-testid="terminal-run-button"
          onClick={runCommand}
          disabled={busy || !program.trim()}
        >
          EXÉCUTER (ALLOWLIST)
        </button>
      </div>
      <pre
        className="mono"
        data-testid="terminal-output"
        style={{ maxHeight: 240, overflow: 'auto', whiteSpace: 'pre-wrap' }}
      >
        {lines.map((l, i) => (
          <div key={i} style={{ color: l.kind === 'refus' ? '#ff6b5e' : undefined }}>
            {l.kind === 'refus' ? `🚫 ${l.text}` : l.text}
          </div>
        ))}
      </pre>
    </section>
  );
}
