import { describe, expect, it } from 'vitest';
import type { EntreeIndex } from './data/types';
import { cleK2, libelleDansIndex } from './graphies';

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
