import React, { useState } from 'react';

import { AppRoute } from '../../types';

export interface UniversalCommandBarProps {
  onNavigate: (route: AppRoute) => void;
  onNewChat?: () => void;
  onSearch?: (query: string) => void;
}

export function UniversalCommandBar({
  onNavigate,
  onNewChat,
  onSearch,
}: UniversalCommandBarProps) {
  const [value, setValue] = useState('');

  const executeCommand = (cmdStr: string) => {
    const cmd = cmdStr.trim().toLowerCase();
    if (!cmd) return;

    if (cmd === '/chat' || cmd === 'chat') {
      onNavigate('chat');
    } else if (cmd === '/hub' || cmd === 'hub') {
      onNavigate('hub');
    } else if (cmd === '/notes' || cmd === 'notes') {
      onNavigate('notes');
    } else if (cmd === '/contacts' || cmd === 'contacts') {
      onNavigate('contacts');
    } else if (cmd === '/agenda' || cmd === 'agenda') {
      onNavigate('agenda');
    } else if (cmd === '/fichiers' || cmd === 'fichiers') {
      onNavigate('fichiers');
    } else if (cmd === '/savoir' || cmd === 'savoir') {
      onNavigate('savoir');
    } else if (cmd === '/system' || cmd === 'system') {
      onNavigate('system');
    } else if (cmd === '/sante' || cmd === 'sante' || cmd === '/santé' || cmd === 'santé') {
      onNavigate('sante');
    } else if (cmd === '/reseau' || cmd === 'reseau' || cmd === '/réseau' || cmd === 'réseau') {
      onNavigate('reseau');
    } else if (cmd === '/connexion' || cmd === 'connexion' || cmd === '/connection' || cmd === 'connection') {
      onNavigate('connexion');
    } else if (cmd === '/images' || cmd === 'images') {
      onNavigate('images');
    } else if (cmd === '/integrations' || cmd === 'integrations') {
      onNavigate('integrations');
    } else if (cmd === '/new' || cmd === 'new') {
      onNavigate('chat');
      onNewChat?.();
    } else {
      onSearch?.(cmdStr);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    executeCommand(value);
    setValue('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      executeCommand(value);
      setValue('');
    }
  };

  return (
    <form className="universal-command-bar" onSubmit={handleSubmit} role="search">
      <div className="command-bar-prefix">
        <span className="prompt-glyph">⌘</span>
      </div>
      <input
        type="text"
        className="universal-command-input"
        data-testid="universal-command-input"
        placeholder="Type command (/chat, /hub, /new) or search modules..."
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
        aria-label="Universal Command Input"
      />
      <div className="command-bar-actions">
        <button
          type="button"
          className="command-chip"
          onClick={() => onNavigate('hub')}
          title="Switch to Hub (/hub)"
        >
          /hub
        </button>
        <button
          type="button"
          className="command-chip"
          onClick={() => onNavigate('chat')}
          title="Switch to Chat (/chat)"
        >
          /chat
        </button>
      </div>
    </form>
  );
}
