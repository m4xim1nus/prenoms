import { describe, expect, it } from 'vitest';
import { capitaliser } from './casse';

describe('capitaliser', () => {
  it.each([
    ['LÉO', 'Léo'],
    ['LOUISE', 'Louise'],
    ['JEAN-PIERRE', 'Jean-Pierre'],
    ['MARIE-JOSÉ', 'Marie-José'],
    ["D'ARCY", "D'Arcy"],
    ['MARIE DE LOURDES', 'Marie De Lourdes'],
    ['NA', 'Na'],
    ['ÉLODIE', 'Élodie']
  ])('%s → %s', (prenom, attendu) => {
    expect(capitaliser(prenom)).toBe(attendu);
  });
});
