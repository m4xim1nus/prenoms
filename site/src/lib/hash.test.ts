import { describe, expect, it } from 'vitest';
import { SEAUX_DPT, SEAUX_NAT, crc32, nomSeau, seau } from './hash';

// Vecteurs partagés avec le pipeline (docs/SPEC.md §2, pipeline/tests/test_hashing.py).
const VECTEURS: [string, number, string, string][] = [
  ['LOUISE', 121853563, '7b', '1b'],
  ['LÉA', 2297774724, '84', '04'],
  ['JEAN-PIERRE', 1757628787, '73', '13'],
  ['NA', 788005234, '72', '12']
];

describe('crc32 et seaux', () => {
  it.each(VECTEURS)('%s', (prenom, crc, nat, dpt) => {
    expect(crc32(prenom)).toBe(crc);
    expect(nomSeau(seau(prenom, SEAUX_NAT), SEAUX_NAT)).toBe(nat);
    expect(nomSeau(seau(prenom, SEAUX_DPT), SEAUX_DPT)).toBe(dpt);
  });

  it('nomme les seaux sur deux chiffres', () => {
    expect([0, 15, 255].map((i) => nomSeau(i, 256))).toEqual(['00', '0f', 'ff']);
    expect([0, 31].map((i) => nomSeau(i, 32))).toEqual(['00', '1f']);
  });
});
