import { describe, expect, it } from 'vitest';
import { orthographesEnPlus, partHorsDominante, partNouvellesOrthographes } from './orthographes';

describe('orthographes', () => {
  it('orthographes en plus pour 100 prénoms', () => {
    expect(orthographesEnPlus(100, 100)).toBe(0);
    expect(orthographesEnPlus(134, 100)).toBeCloseTo(34);
    expect(orthographesEnPlus(10, 0)).toBe(0);
  });
  it('part hors dominante', () => {
    expect(partHorsDominante(1000, 100)).toBe(10);
    expect(partHorsDominante(0, 0)).toBe(0);
  });
  it('part de la hausse venue de nouvelles orthographes', () => {
    // 1000 → 1500 orthographes, dont 400 nouveaux prénoms : 100 sont des orthographes en plus.
    expect(partNouvellesOrthographes({ N2: 1000, N3: 900 }, { N2: 1500, N3: 1300 })).toBeCloseTo(
      20
    );
    expect(partNouvellesOrthographes({ N2: 1500, N3: 1300 }, { N2: 1000, N3: 900 })).toBeNull();
    // Aucune nouvelle orthographe de prénom existant : 0 %.
    expect(partNouvellesOrthographes({ N2: 10, N3: 10 }, { N2: 20, N3: 20 })).toBe(0);
  });
});
