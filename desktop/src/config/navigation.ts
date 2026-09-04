import { AppRoute } from '../types';

export interface NavigationItem {
  route: AppRoute;
  label: string;
  icon: string;
  testId: string;
}

/** The single source of truth for the modules exposed in the global rail. */
export const NAVIGATION_ITEMS: NavigationItem[] = [
  { route: 'hub', label: 'HUB', icon: '⬡', testId: 'nav-btn-hub' },
  { route: 'chat', label: 'CHAT', icon: '💬', testId: 'nav-btn-chat' },
  { route: 'notes', label: 'NOTES', icon: '📝', testId: 'nav-btn-notes' },
  { route: 'contacts', label: 'CONTACTS', icon: '👥', testId: 'nav-btn-contacts' },
  { route: 'agenda', label: 'AGENDA', icon: '📅', testId: 'nav-btn-agenda' },
  { route: 'fichiers', label: 'FICHIERS', icon: '📁', testId: 'nav-btn-fichiers' },
  { route: 'savoir', label: 'SAVOIR', icon: '🧠', testId: 'nav-btn-savoir' },
  { route: 'system', label: 'SYSTÈME', icon: '⚙️', testId: 'nav-btn-system' },
  { route: 'sante', label: 'SANTÉ', icon: '🩺', testId: 'nav-btn-sante' },
  { route: 'reseau', label: 'RÉSEAU', icon: '🌐', testId: 'nav-btn-reseau' },
  { route: 'connexion', label: 'CONNEXION', icon: '📶', testId: 'nav-btn-connexion' },
  { route: 'images', label: 'IMAGES', icon: '🖼', testId: 'nav-btn-images' },
  { route: 'skills', label: 'SKILLS', icon: '🧩', testId: 'nav-btn-skills' },
  { route: 'integrations', label: 'INTÉGR.', icon: '🔗', testId: 'nav-btn-integrations' },
  { route: 'ops', label: 'OPS', icon: '🎛', testId: 'nav-btn-ops' },
];

const ROUTE_ALIASES: Record<string, AppRoute> = {
  hub: 'hub',
  chat: 'chat',
  notes: 'notes',
  contacts: 'contacts',
  agenda: 'agenda',
  fichiers: 'fichiers',
  savoir: 'savoir',
  system: 'system',
  sante: 'sante',
  santé: 'sante',
  reseau: 'reseau',
  réseau: 'reseau',
  connexion: 'connexion',
  connection: 'connexion',
  images: 'images',
  skills: 'skills',
  integrations: 'integrations',
  intégrations: 'integrations',
  ops: 'ops',
};

export function routeFromCommand(value: string): AppRoute | null {
  const normalized = value.trim().toLowerCase().replace(/^\//, '');
  return ROUTE_ALIASES[normalized] ?? null;
}
