import React, { useState } from 'react';

import { AppRoute } from '../../types';
import { routeFromCommand } from '../../config/navigation';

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

    if (cmd === '/new' || cmd === 'new') {
      onNavigate('chat');
      onNewChat?.();
    } else {
      const route = routeFromCommand(cmd);
      if (route) onNavigate(route);
      else onSearch?.(cmdStr);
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
        placeholder="Commande (/chat, /hub, /new) ou recherche de module…"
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
          title="Ouvrir le Hub (/hub)"
        >
          /hub
        </button>
        <button
          type="button"
          className="command-chip"
          onClick={() => onNavigate('chat')}
          title="Ouvrir le Chat (/chat)"
        >
          /chat
        </button>
      </div>
    </form>
  );
}
