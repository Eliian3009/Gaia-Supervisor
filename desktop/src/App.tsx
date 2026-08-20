import { useState } from 'react';
import './styles/copper-console.css';
import { HubStage } from './features/hub/HubStage';
import { ChatStage } from './features/chat/ChatStage';

export type ActiveRoute = 'hub' | 'chat';

export function App() {
  const [activeRoute, setActiveRoute] = useState<ActiveRoute>('hub');

  return (
    <div className="app-container">
      <header className="copper-header">
        <div className="copper-title-badge">
          <div className="copper-badge-led" />
          <span className="copper-title">Gaia-OS Copper Console</span>
        </div>
        <div className="copper-system-status">
          TRUST=0 : ACTIVE | OLLAMA : LOCAL
        </div>
      </header>

      <div className="app-main">
        <nav className="nav-rail" aria-label="Module navigation">
          <button
            type="button"
            className={`nav-button ${activeRoute === 'hub' ? 'active' : ''}`}
            onClick={() => setActiveRoute('hub')}
            aria-label="Hub"
          >
            <span>HUB</span>
          </button>

          <button
            type="button"
            className={`nav-button ${activeRoute === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveRoute('chat')}
            aria-label="Chat"
          >
            <span>CHAT</span>
          </button>
        </nav>

        <main className="stage-content">
          {activeRoute === 'hub' && <HubStage />}
          {activeRoute === 'chat' && <ChatStage />}
        </main>
      </div>
    </div>
  );
}

export default App;
