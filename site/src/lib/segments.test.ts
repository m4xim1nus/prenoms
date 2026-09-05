import { describe, expect, it } from 'vitest';
import type { Serie } from './data/types';
import { decouper, plages, plagesReelles } from './segments';

const P = (valeur: number): [number, number, number] => [valeur, 1, valeur / 10];

describe('decouper', () => {
  it('sépare les segments aux trous et note les absents', () => {
    const serie: Serie = [P(100), P(120), null, null, P(50), null];
    const d = decouper(serie, 20);
    expect(d.absents).toEqual([2, 3, 5]);
    expect(d.segments.map((s) => s.points.map((p) => p.annee))).toEqual([[1900, 1901], [1904]]);
    expect(d.segments.every((s) => !s.faible)).toBe(true);
    expect(d.points.map((p) => p.valeur)).toEqual([100, 120, 50]);
  });

  it('coupe au changement d’état faible, point frontière partagé', () => {
    const serie: Serie = [P(100), P(60), P(15), P(5), P(40), P(80)];
    const d = decouper(serie, 20);
    expect(d.segments.map((s) => [s.faible, s.points.map((p) => p.i)])).toEqual([
      [false, [0, 1, 2]],
      [true, [2, 3, 4]],
      [false, [4, 5]]
    ]);
  });

  it('série vide ou entièrement absente', () => {
    const d = decouper([null, null, null], 20);
    expect(d.segments).toEqual([]);
    expect(d.absents).toEqual([0, 1, 2]);
  });
});

describe('plages', () => {
  it('regroupe les indices consécutifs', () => {
    expect(plages([3, 4, 5, 9, 11, 12])).toEqual([
      [3, 5],
      [9, 9],
      [11, 12]
    ]);
    expect(plages([])).toEqual([]);
  });
});

describe('plagesReelles', () => {
  it('regroupe les points présents consécutifs, sans égard à l’effectif', () => {
    const serie: Serie = [P(100), P(5), null, P(5), null, null, P(50), P(60)];
    expect(plagesReelles(decouper(serie, 20)).map((pl) => pl.map((p) => p.i))).toEqual([
      [0, 1],
      [3],
      [6, 7]
    ]);
    expect(plagesReelles(decouper([null, null], 20))).toEqual([]);
  });
});
