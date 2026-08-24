import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { App } from '../App';
import { MockTauriBackend, setTauriBackend } from '../services/tauri';

describe('Studio Images (ComfyUI local)', () => {
  let backend: MockTauriBackend;

  beforeEach(() => {
    backend = new MockTauriBackend();
    setTauriBackend(backend);
  });

  it('shows NON DISPONIBLE when ComfyUI is absent and disables generation', async () => {
    render(<App />);

    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/images' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });

    await waitFor(() => expect(screen.getByTestId('images-stage')).toBeInTheDocument());
    await waitFor(() => expect(screen.getByTestId('comfyui-unavailable')).toBeInTheDocument());

    const generateBtn = screen.getByTestId('image-generate-button');
    expect(generateBtn).toBeDisabled();
  });

  it('refuses to simulate a generation even if prompted', async () => {
    render(<App />);
    const cmdInput = screen.getByTestId('universal-command-input');
    fireEvent.change(cmdInput, { target: { value: '/images' } });
    fireEvent.keyDown(cmdInput, { key: 'Enter', code: 'Enter' });
    await waitFor(() => expect(screen.getByTestId('images-stage')).toBeInTheDocument());

    // Direct backend call must refuse truthfully.
    const r = await backend.generateImageViaComfyui({ prompt: 'x', width: 64, height: 64, steps: 4 });
    expect(r.success).toBe(false);
    expect(r.refusal_reason).toMatch(/NON DISPONIBLE/);
    expect(r.job_id).toBeNull();
  });
});
