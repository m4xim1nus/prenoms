import { describe, expect, it } from 'vitest';
import { attribuerCouleurs } from './traces';

describe('attribuerCouleurs', () => {
  it('attribue dans l’ordre d’arrivée', () => {
    const c = attribuerCouleurs(['LOUISE', 'LÉA'], new Map());
    expect([...c]).toEqual([
      ['LOUISE', 1],
      ['LÉA', 2]
    ]);
  });
  it('garde la couleur d’un prénom quand on en retire un autre', () => {
    const c1 = attribuerCouleurs(['A', 'B', 'C'], new Map());
    const c2 = attribuerCouleurs(['B', 'C'], c1);
    expect(c2.get('B')).toBe(2);
    expect(c2.get('C')).toBe(3);
    const c3 = attribuerCouleurs(['B', 'C', 'D'], c2);
    expect(c3.get('D')).toBe(1);
  });
});
