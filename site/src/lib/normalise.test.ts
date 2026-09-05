import { describe, expect, it } from 'vitest';
import { lettreIndex, normaliser } from './normalise';

describe('normaliser', () => {
  it.each([
    ['LÉA', 'lea'],
    ['LÉÀ', 'lea'],
    ['JEAN-PIERRE', 'jean-pierre'],
    ['NA', 'na'],
    ['ÖZGÜR', 'ozgur'],
    ['Léa', 'lea']
  ])('%s → %s', (prenom, attendu) => {
    expect(normaliser(prenom)).toBe(attendu);
  });
});

describe('lettreIndex', () => {
  it('donne la première lettre normalisée', () => {
    expect(lettreIndex('ÉLODIE')).toBe('e');
    expect(lettreIndex('louise')).toBe('l');
  });
  it('renvoie _ hors a-z', () => {
    expect(lettreIndex('')).toBe('_');
    expect(lettreIndex("'AINA")).toBe('_');
  });
});
