import { describe, expect, it } from 'vitest';
import type { LigneAnnee } from './data/types';
import { calculerTendances } from './tendances';

// Deux « années » inventées ; planchers France : 20 au début, 50 à la fin.
const A1: LigneAnnee[] = [
  ['LOUISE', 3000, 1, 80],
  ['MARIE', 1000, 2, 30],
  ['ALBA', 25, 10, 1],
  ['GINETTE', 200, 5, 6],
  ['RARE', 10, 50, 0.3],
  ['DISPARUE', 100, 8, 3]
];
const A2: LigneAnnee[] = [
  ['LOUISE', 3100, 1, 82],
  ['MARIE', 600, 3, 15],
  ['ALBA', 400, 4, 10],
  ['GINETTE', 40, 30, 1],
  ['RARE', 300, 6, 8],
  ['NOUVELLE', 500, 2, 12]
];

describe('hausses', () => {
  const t = calculerTendances(A1, A2, [20, 50], 'hausses', 10);
  it('classe par variation décroissante, planchers aux deux années', () => {
    expect(t.lignes.map((l) => l.prenom)).toEqual(['ALBA', 'LOUISE', 'MARIE']);
    expect(t.lignes[0]).toMatchObject({
      valeur1: 25,
      valeur2: 400,
      indice1: 1,
      indice2: 10,
      variation: 10
    });
    expect(t.classables).toBe(3);
  });
  it('liste à part les apparus ou trop rares au début', () => {
    expect(t.horsClassement).toEqual([
      { prenom: 'NOUVELLE', valeur: 500 },
      { prenom: 'RARE', valeur: 300 }
    ]);
  });
  it('tronque à n', () => {
    expect(calculerTendances(A1, A2, [20, 50], 'hausses', 2).lignes).toHaveLength(2);
  });
});

describe('baisses', () => {
  const t = calculerTendances(A1, A2, [20, 50], 'baisses', 10);
  it('classe par variation croissante avec les planchers inversés', () => {
    // GINETTE : 200 → 40 (≥ 50 au début, ≥ 20 à la fin), variation 1/6.
    // ALBA (25) et RARE (10) sont sous le plancher de 50 au début : non classés.
    expect(t.lignes.map((l) => l.prenom)).toEqual(['GINETTE', 'MARIE', 'LOUISE']);
    expect(t.lignes[0].variation).toBeCloseTo(1 / 6);
  });
  it('liste à part les disparus ou trop rares à la fin', () => {
    expect(t.horsClassement).toEqual([{ prenom: 'DISPARUE', valeur: 100 }]);
  });
});

describe('cas limites', () => {
  it('rien de classable', () => {
    const t = calculerTendances(A1, A2, [1000, 5000], 'hausses', 10);
    expect(t.lignes).toEqual([]);
    expect(t.classables).toBe(0);
  });
});

describe('familles regroupées', () => {
  it('reporte le nombre d’orthographes de la famille', () => {
    const d: LigneAnnee[] = [
      ['MATHÉO', 400, 1, 20, 5],
      ['LOUISE', 300, 2, 15]
    ];
    const f: LigneAnnee[] = [
      ['MATHÉO', 800, 1, 40, 5],
      ['LOUISE', 300, 2, 15]
    ];
    const t = calculerTendances(d, f, [20, 50], 'hausses', 10);
    expect(t.lignes.map((l) => [l.prenom, l.orthographes])).toEqual([
      ['MATHÉO', 5],
      ['LOUISE', undefined]
    ]);
  });
});
