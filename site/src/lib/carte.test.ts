import { describe, expect, it } from 'vitest';
import { etiquettes, lienWiktionnaire, lireCarte, phraseDemiVie, phraseGeneration } from './carte';
import type { LigneCarte } from './data/types';
import { entier } from './format';

// KEVIN, garçons : pic 1992, feu de paille, sans département typique.
const KEVIN: LigneCarte = [
  1992,
  13375,
  6,
  6,
  'f',
  null,
  [168250, 1989, 1992, 1996],
  [],
  'De l’anglais Kevin.',
  '',
  -40
];
// NOLWENN, filles : pas d'origine connue, trois départements.
const NOLWENN: LigneCarte = [
  2001,
  665,
  8,
  4,
  '',
  null,
  [15730, 1987, 1996, 2002],
  [
    ['29', 7],
    ['56', 6],
    ['22', 5]
  ],
  '',
  '',
  null
];
// JULES : deux époques, pas encore redescendu.
const JULES: LigneCarte = [
  2015,
  5155,
  12,
  null,
  '',
  [1900, 1976, 2013],
  [175905, 1919, 2002, 2014],
  [],
  'Du latin Julius.',
  'r',
  3
];

describe('lireCarte', () => {
  it('déplie une ligne', () => {
    const k = lireCarte(KEVIN);
    expect(k.pic).toBe(1992);
    expect(k.origine).toBe('De l’anglais Kevin.');
    expect(k.moitie).toBe(1992);
    expect(lireCarte(NOLWENN).departements).toEqual([
      { code: '29', q: 7 },
      { code: '56', q: 6 },
      { code: '22', q: 5 }
    ]);
    expect(lireCarte(NOLWENN).origine).toBe('');
    expect(lireCarte(JULES).epoques).toEqual([1900, 1976, 2013]);
  });
});

describe('étiquettes et lien', () => {
  it('ordonne les étiquettes', () => {
    expect(etiquettes(lireCarte(KEVIN))).toEqual(['Feu de paille']);
    expect(etiquettes(lireCarte(JULES))).toEqual(['Deux époques']);
    expect(etiquettes({ ...lireCarte(JULES), profils: 'di', etiquette: 'd' })).toEqual([
      'En décollage',
      'Durable',
      'Intemporel',
      'Deux époques'
    ]);
  });
  it('lien vers le Wiktionnaire', () => {
    expect(lienWiktionnaire('Jean-Pierre')).toBe('https://fr.wiktionary.org/wiki/Jean-Pierre');
    expect(lienWiktionnaire('Inès')).toBe('https://fr.wiktionary.org/wiki/In%C3%A8s');
  });
});

describe('phrases', () => {
  it('génération', () => {
    expect(phraseGeneration(lireCarte(JULES), '1', 1900)).toBe(
      `${entier(175905)} garçons nés en France depuis 1900 : un quart avant 1919, la moitié avant 2002, trois quarts avant 2014.`
    );
  });
  it('demi-vies', () => {
    expect(phraseDemiVie(lireCarte(KEVIN), 1900)).toBe(
      '6 ans pour monter de la moitié de son pic à son pic, 6 ans pour retomber à la moitié.'
    );
    expect(phraseDemiVie(lireCarte(JULES), 1900)).toBe(
      '12 ans pour monter de la moitié de son pic à son pic, pas encore retombé à la moitié.'
    );
  });
});
