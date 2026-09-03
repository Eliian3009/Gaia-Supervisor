import { describe, expect, it } from 'vitest';
import { NAVIGATION_ITEMS, routeFromCommand } from '../config/navigation';

describe('Navigation contract', () => {
  it('keeps every global module route unique and testable', () => {
    const routes = NAVIGATION_ITEMS.map((item) => item.route);
    const testIds = NAVIGATION_ITEMS.map((item) => item.testId);

    expect(new Set(routes).size).toBe(routes.length);
    expect(new Set(testIds).size).toBe(testIds.length);
    expect(routes).toEqual(expect.arrayContaining([
      'hub', 'chat', 'notes', 'contacts', 'agenda', 'fichiers', 'savoir',
      'system', 'sante', 'reseau', 'connexion', 'images', 'skills',
      'integrations', 'ops',
    ]));
  });

  it.each([
    ['/chat', 'chat'],
    [' Santé ', 'sante'],
    ['/réseau', 'reseau'],
    ['/connection', 'connexion'],
    ['skills', 'skills'],
    ['/integrations', 'integrations'],
    ['ops', 'ops'],
  ])('resolves %s to %s', (command, route) => {
    expect(routeFromCommand(command)).toBe(route);
  });

  it('returns null for free-form search text', () => {
    expect(routeFromCommand('trouve mes notes')).toBeNull();
  });
});
