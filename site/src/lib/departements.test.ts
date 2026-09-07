import { describe, expect, it } from 'vitest';
import { rangDepartement, trierDepartements } from './departements';

describe('trierDepartements', () => {
  it('remet 01-09 et la Corse à leur place, quel que soit l’ordre des clés', () => {
    const codes = trierDepartements({
      '10': 'Aube',
      '976': 'Mayotte',
      '2B': 'Haute-Corse',
      '01': 'Ain',
      '21': 'Côte-d’Or',
      '2A': 'Corse-du-Sud',
      '19': 'Corrèze',
      '95': 'Val-d’Oise',
      '09': 'Ariège'
    }).map(([code]) => code);
    expect(codes).toEqual(['01', '09', '10', '19', '2A', '2B', '21', '95', '976']);
  });
  it('la Corse est entre 19 et 21', () => {
    expect(rangDepartement('19')).toBeLessThan(rangDepartement('2A'));
    expect(rangDepartement('2A')).toBeLessThan(rangDepartement('2B'));
    expect(rangDepartement('2B')).toBeLessThan(rangDepartement('21'));
  });
});
