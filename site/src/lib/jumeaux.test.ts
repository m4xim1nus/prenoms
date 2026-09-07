import { describe, expect, it } from 'vitest';
import type { Serie } from './data/types';
import { aTracer, NB_VOISINS, pointsPopularite, sexeDominant } from './jumeaux';

const P = (valeur: number): [number, number, number] => [valeur, 1, valeur / 10];

describe('sexeDominant', () => {
  it('prend le sexe au plus grand cumul, garçons à égalité', () => {
    expect(sexeDominant({ '1': [P(5), null], '2': [P(100), P(200)] })).toBe('2');
    expect(sexeDominant({ '1': [P(50)], '2': [P(50)] })).toBe('1');
    expect(sexeDominant({ '2': [P(5)] })).toBe('2');
  });
  it('null sans série, ou sans aucune naissance', () => {
    expect(sexeDominant(undefined)).toBeNull();
    expect(sexeDominant({})).toBeNull();
    expect(sexeDominant({ '1': [null, null] })).toBeNull();
  });
});

describe('aTracer', () => {
  it('garde les huit premiers des dix du pipeline, couleur = rang', () => {
    const dix = 'ABCDEFGHIJ'.split('');
    const t = aTracer(dix);
    expect(t).toHaveLength(NB_VOISINS);
    expect(NB_VOISINS).toBe(8);
    expect(t[0]).toEqual({ prenom: 'A', couleur: 1 });
    expect(t[7]).toEqual({ prenom: 'H', couleur: 8 });
    expect(aTracer(['X'])).toEqual([{ prenom: 'X', couleur: 1 }]);
  });
});

describe('pointsPopularite', () => {
  it('omet les années absentes et date les points', () => {
    const serie: Serie = [P(10), null, P(30)];
    expect(pointsPopularite(serie, 1900)).toEqual([
      [1900, 1],
      [1902, 3]
    ]);
    expect(pointsPopularite(undefined, 1900)).toEqual([]);
  });
});
