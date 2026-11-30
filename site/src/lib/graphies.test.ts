import { describe, expect, it } from 'vitest';
import type { EntreeIndex, LigneGlobal, Serie } from './data/types';
import { cleK2, libelleDansIndex, partsGraphies, reechelonner } from './graphies';

describe('cleK2', () => {
  // Mêmes vecteurs que pipeline/tests/test_graphies.py
  it.each([
    ['JÉRÔME', 'jerome'],
    ['JEROME', 'jerome'],
    ['LÉO-PAUL', 'leopaul'],
    ['ROSE LINE', 'roseline'],
    ["N'DEYE", 'ndeye'],
    ['LÆTITIA', 'lætitia'],
    ['MATTHÉO', 'mattheo']
  ])('%s → %s', (prenom, attendu) => {
    expect(cleK2(prenom)).toBe(attendu);
  });
});

describe('libelleDansIndex', () => {
  const index: EntreeIndex[] = [
    ['JEAN', 1900000, 5000],
    ['JÉRÔME', 208000, 200, 'JÉRÔME'],
    ['JEAN-PAUL', 90000, 0]
  ];
  it('garde un prénom présent tel quel', () => {
    expect(libelleDansIndex('JEAN', index)).toBe('JEAN');
  });
  it('ramène une graphie fusionnée à sa famille', () => {
    expect(libelleDansIndex('JEROME', index)).toBe('JÉRÔME');
    expect(libelleDansIndex('JÉROME', index)).toBe('JÉRÔME');
    expect(libelleDansIndex('JEANPAUL', index)).toBe('JEAN-PAUL');
  });
  it('renvoie null pour un prénom inconnu', () => {
    expect(libelleDansIndex('JEHAN', index)).toBeNull();
  });
});

describe('reechelonner', () => {
  it('recalcule la popularité contre le prénom moyen des familles K3, rang inconnu', () => {
    const serie: Serie = Array.from({ length: 126 }, () => null);
    serie[125] = [3075, 1, 70.59];
    serie[124] = [100, 50, 2.3];
    const global: LigneGlobal[] = [
      [2025, 289320, 4554],
      [2024, 300000, 5000]
    ];
    const r = reechelonner(serie, global);
    expect(r[125]).toEqual([3075, 0, Math.round(((3075 * 4554) / 289320) * 100) / 100]);
    expect(r[124]).toEqual([100, 0, 1.67]);
    expect(r[0]).toBeNull();
  });
});

describe('partsGraphies', () => {
  const v = (...xs: (number | null)[]) => xs;
  it('garde les plus données, réunit les autres, coupe le début', () => {
    const { lignes, total, debut } = partsGraphies(
      [
        ['MATTÉO', v(null, 10, 400, 825)],
        ['MATHÉO', v(null, null, 500, 735)],
        ['MATÉO', v(null, null, 100, 450)],
        ['MATTHÉO', v(5, null, 30, 25)],
        ['MATEHO', v(null, null, 5, null)],
        ['MATHEÓ', v(null, null, null, 5)]
      ],
      3
    );
    expect(lignes.map((l) => l.prenom)).toEqual(['MATHÉO', 'MATTÉO', 'MATÉO', null]);
    expect(lignes[3]).toMatchObject({ nombre: 3, valeurs: [5, null, 35, 30] });
    expect(total).toEqual([5, 10, 1035, 2040]);
    expect(debut).toBe(2); // 5 et 10 < 5 % de 2 040
  });
  it('ne crée pas « 1 autre » : la graphie restante garde son nom', () => {
    const { lignes } = partsGraphies(
      [
        ['A', v(10)],
        ['B', v(5)]
      ],
      1
    );
    expect(lignes.map((l) => l.prenom)).toEqual(['A', 'B']);
  });
});
