import { describe, expect, it } from 'vitest';
import { decimal, entier, fois, naissances, popularite, pourDixMille, variation } from './format';

const F = ' ';
const NB = ' ';

describe('nombres', () => {
  it('groupe les milliers à l’espace fine', () => {
    expect(entier(3070)).toBe(`3${F}070`);
    expect(entier(541985)).toBe(`541${F}985`);
    expect(entier(5)).toBe('5');
    expect(entier(1234567)).toBe(`1${F}234${F}567`);
  });
  it('met la virgule décimale', () => {
    expect(decimal(3.14159, 2)).toBe('3,14');
    expect(decimal(1234.5, 1)).toBe(`1${F}234,5`);
    expect(decimal(2, 0)).toBe('2');
  });
  it('popularité : 0 décimale ≥ 10, 1 en dessous', () => {
    expect(popularite(80.09)).toBe('80');
    expect(popularite(102.98)).toBe('103');
    expect(popularite(17.82)).toBe('18');
    expect(popularite(9.96)).toBe('10,0');
    expect(popularite(0.42)).toBe('0,4');
    expect(popularite(0.02)).toBe('0,0');
  });
  it('pour 10 000 à une décimale', () => {
    expect(pourDixMille(3070, 297500)).toBe('103,2');
  });
  it('variation en × ou ÷', () => {
    expect(variation(3.24)).toBe(`×${NB}3,2`);
    expect(variation(1)).toBe(`×${NB}1,0`);
    expect(variation(1 / 3.24)).toBe(`÷${NB}3,2`);
  });
});

describe('phrases', () => {
  it('fois plus / fois moins', () => {
    expect(fois(80.09)).toBe('80 fois plus');
    expect(fois(0.125)).toBe('8,0 fois moins');
    expect(fois(0.02)).toBe('50 fois moins');
    expect(fois(1.02)).toBe('à peu près autant');
    expect(fois(0.97)).toBe('à peu près autant');
  });
  it('naissances', () => {
    expect(naissances(3070)).toBe(`3${F}070${NB}naissances`);
    expect(naissances(5)).toBe(`5${NB}naissances`);
  });
});
