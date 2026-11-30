import { describe, expect, it } from 'vitest';
import {
  centrer,
  classeLongueur,
  classeTendance,
  dansTopDecennie,
  departementsTypiques,
  distance,
  enumerer,
  filtresActifs,
  garder,
  idees,
  lireLigne,
  rapportTendance,
  ressemblance,
  tranche,
  TRANCHES_DEFAUT,
  type Criteres,
  type Idee
} from './idees';
import type { LigneChoix } from './data/types';

const AUCUN: Criteres = {
  tranches: TRANCHES_DEFAUT,
  tendances: [],
  profils: [],
  eviter: [],
  debut: '',
  fin: '',
  longueurs: [],
  dpt: null
};

const plat = (v: number) => Array(25).fill(v);
// Lignes au format du catalogue (`choix/{sexe}.json`).
const LIGNES: LigneChoix[] = [
  ['GABRIEL', 4715, 1, '', 1 << 9, '', 5, [...plat(5).slice(0, 12), ...plat(15).slice(0, 13)]],
  ['JEANNE', 590, -6, 'i', 1 << 5, '974', 4, plat(8), 'JEAN'],
  ['EWEN', 120, 20, 'n', 0, '29', 2, [...plat(-20).slice(0, 18), ...plat(0).slice(0, 7)]],
  ['ALPHONSE', 0, null, '', 1, '', 1, [...plat(5).slice(0, 5), ...plat(-20).slice(0, 20)]],
  ['LISANDRU', 15, null, '', 0, '2A', 1, plat(-10)]
];
const CATALOGUE: Idee[] = LIGNES.map(lireLigne);
const parCle = (c: string) => CATALOGUE.find((i) => i.cle === c)!;

describe('lignes du catalogue', () => {
  it('nomme la famille pour le sexe', () => {
    expect(parCle('JEANNE').nom).toBe('JEAN');
    expect(parCle('GABRIEL').nom).toBe('GABRIEL');
    expect(parCle('JEANNE').profils).toEqual(['i']);
  });
});

describe('tranches, tendance, décennies, longueur', () => {
  it('range les naissances', () => {
    expect([0, 5, 19, 20, 50, 199, 200, 999, 1000].map((v) => tranche(v).code).join('')).toBe(
      '011233445'
    );
  });
  it('classe la tendance au seuil × 1,5', () => {
    expect(classeTendance(null)).toBeNull();
    expect(classeTendance(18)).toBe('h'); // 10^0,18 = 1,51
    expect(classeTendance(17)).toBe('s'); // 1,48
    expect(classeTendance(-18)).toBe('b');
    expect(rapportTendance(30)).toBeCloseTo(1.995, 3);
  });
  it('lit le top 100 des décennies', () => {
    expect(dansTopDecennie(1 << 9, 1990)).toBe(true);
    expect(dansTopDecennie(1 << 9, 1980)).toBe(false);
  });
  it('compte les lettres sans accents ni tiret', () => {
    expect(classeLongueur('LÉA')).toBe('c');
    expect(classeLongueur('JEAN-LUC')).toBe('l');
    expect(classeLongueur('LOUISE')).toBe('m');
  });
});

describe('filtres', () => {
  it('écarte les absents par défaut', () => {
    expect(garder(parCle('ALPHONSE'), AUCUN)).toBe(false);
    expect(garder(parCle('ALPHONSE'), { ...AUCUN, tranches: '0' })).toBe(true);
  });
  it('tendance : sans tendance (moins de 20 naissances), écarté dès qu’on filtre', () => {
    expect(garder(parCle('LISANDRU'), { ...AUCUN, tendances: ['s'] })).toBe(false);
    expect(garder(parCle('EWEN'), { ...AUCUN, tendances: ['h'] })).toBe(true);
    expect(garder(parCle('JEANNE'), { ...AUCUN, tendances: ['h', 'b'] })).toBe(false);
  });
  it('profils en « ou », génération, sonorité sur le nom du sexe, département', () => {
    expect(garder(parCle('JEANNE'), { ...AUCUN, profils: ['i', 'n'] })).toBe(true);
    expect(garder(parCle('GABRIEL'), { ...AUCUN, profils: ['i'] })).toBe(false);
    expect(garder(parCle('GABRIEL'), { ...AUCUN, eviter: [1990] })).toBe(false);
    expect(garder(parCle('GABRIEL'), { ...AUCUN, eviter: [1980] })).toBe(true);
    expect(garder(parCle('JEANNE'), { ...AUCUN, fin: 'an' })).toBe(true); // JEAN
    expect(garder(parCle('JEANNE'), { ...AUCUN, fin: 'ne' })).toBe(false);
    expect(garder(parCle('EWEN'), { ...AUCUN, debut: 'É', longueurs: ['c'] })).toBe(true);
    expect(garder(parCle('EWEN'), { ...AUCUN, dpt: '29' })).toBe(true);
    expect(garder(parCle('GABRIEL'), { ...AUCUN, dpt: '29' })).toBe(false);
  });
  it('compte les filtres actifs hors tranches', () => {
    expect(filtresActifs(AUCUN)).toBe(0);
    expect(filtresActifs({ ...AUCUN, tranches: '3', fin: 'o', eviter: [1980, 1990] })).toBe(2);
  });
  it('liste les départements typiques', () => {
    expect([...departementsTypiques(CATALOGUE)]).toEqual([
      ['974', 1],
      ['29', 1],
      ['2A', 1]
    ]);
  });
});

describe('ressemblance', () => {
  it('centre et mesure en log10', () => {
    expect(centrer([10, 30])).toEqual([-1, 1]);
    expect(distance([0, 0], [1, 1])).toBe(1);
  });
  it('ne voit pas le niveau : deux histoires parallèles sont à distance nulle', () => {
    expect(distance(centrer(plat(8)), centrer(plat(-10)))).toBe(0);
  });
  it('noyau : proche d’un prénom compte, proche de deux passe devant', () => {
    const a = [0, 0];
    const b = [1, 1];
    const prochesDeA = ressemblance([0, 0], [a, b]);
    const entreLesDeux = ressemblance([0.1, 0.1], [a, [0.2, 0.2]]);
    expect(prochesDeA.proche).toBe(0);
    expect(prochesDeA.score).toBeCloseTo(1, 6);
    expect(entreLesDeux.score).toBeGreaterThan(prochesDeA.score);
  });
  it('classe par ressemblance avec les prénoms aimés, sans eux', () => {
    const centrees = new Map(CATALOGUE.map((i) => [i.cle, centrer(i.fenetres)]));
    const res = idees(CATALOGUE, centrees, ['EWEN'], { ...AUCUN, tranches: '012345' });
    expect(res.map((r) => r.idee.cle)).not.toContain('EWEN');
    expect(res[0].idee.cle).toBe('GABRIEL'); // la même marche, à un niveau près
    expect(res.every((r) => r.proche === 0)).toBe(true);
  });
  it('sans prénom aimé, garde l’ordre du catalogue (naissances)', () => {
    const res = idees(CATALOGUE, new Map(), [], AUCUN);
    expect(res.map((r) => r.idee.cle)).toEqual(['GABRIEL', 'JEANNE', 'EWEN', 'LISANDRU']);
  });
});

describe('phrase', () => {
  it('énumère', () => {
    expect(enumerer(['Louise'])).toBe('Louise');
    expect(enumerer(['Louise', 'Alice'])).toBe('Louise et Alice');
    expect(enumerer(['Louise', 'Alice', 'Rose'])).toBe('Louise, Alice et Rose');
  });
});
