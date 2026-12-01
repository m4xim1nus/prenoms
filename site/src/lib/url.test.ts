import { describe, expect, it } from 'vitest';
import {
  ecrireCourbes,
  ecrireGlobal,
  ecrireIdees,
  lienIdees,
  lireIdees,
  ecrireJumeaux,
  ecrireTendances,
  ecrireTop,
  lienCourbe,
  lienVue,
  lireCourbes,
  lireGlobal,
  lireJumeaux,
  lireTendances,
  lireTop
} from './url';

const sp = (q: string) => new URLSearchParams(q);

describe('lienVue', () => {
  it('conserve s, d, n et rien d’autre', () => {
    expect(lienVue(sp('p=louise&s=2&d=75&n=50&m=naissances'), '/top')).toBe('/top?s=2&d=75&n=50');
    expect(lienVue(sp(''), '/global')).toBe('/global');
  });
  it('repart du souvenir de la vue visée, sexe et zone courants par-dessus', () => {
    const souvenir = sp('p=louise,léa&s=2&d=75&m=naissances');
    expect(decodeURIComponent(lienVue(sp('s=1&d=13&n=50'), '/', souvenir, '/top'))).toBe(
      '/?p=louise,léa&s=1&d=13&m=naissances'
    );
  });
  it('ne retire que les paramètres que la vue courante porte', () => {
    const souvenir = sp('p=louise&s=2&d=75');
    // /global n'a pas de sexe : `s` du souvenir reste ; revenu à la France, `d` part.
    expect(decodeURIComponent(lienVue(sp(''), '/', souvenir, '/global'))).toBe('/?p=louise&s=2');
    // Une vue inconnue recopie tout, comme avant.
    expect(decodeURIComponent(lienVue(sp('d=13'), '/', souvenir))).toBe('/?p=louise&d=13');
  });
  it('la vue Jumeaux, nationale, porte le sexe mais jamais le département', () => {
    const souvenir = sp('p=louise&s=2&d=75');
    // Depuis /similaires : `s` recopié, `d` des courbes conservé.
    expect(decodeURIComponent(lienVue(sp('p=alice&s=1'), '/', souvenir, '/similaires'))).toBe(
      '/?p=louise&s=1&d=75'
    );
    // Vers /similaires : `d` de la vue courante n'est pas recopié.
    expect(lienVue(sp('s=2&d=75&n=50'), '/similaires', null, '/top')).toBe('/similaires?s=2');
  });
});

describe('courbes', () => {
  it('lit les défauts', () => {
    expect(lireCourbes(sp(''))).toEqual({
      prenoms: [],
      sexe: null,
      dpt: null,
      mesure: 'popularite',
      echelle: 'log',
      autres: [],
      regroupe: false,
      carte: null
    });
  });
  it('ne lit en c qu’un prénom de p', () => {
    expect(lireCourbes(sp('p=louise,alice&c=alice')).carte).toBe('ALICE');
    expect(lireCourbes(sp('p=louise&c=alice')).carte).toBe(null);
  });
  it('remonte les prénoms en clés Insee, dédoublonne, plafonne à 8', () => {
    const e = lireCourbes(sp('p=louise,léa,Louise,jean-pierre&s=2'));
    expect(e.prenoms).toEqual(['LOUISE', 'LÉA', 'JEAN-PIERRE']);
    const dix = lireCourbes(sp('p=a,b,c,d,e,f,g,h,i,j'));
    expect(dix.prenoms).toHaveLength(8);
  });
  it('ignore les valeurs invalides', () => {
    const e = lireCourbes(sp('s=3&d=xx&m=foo&e=bar'));
    expect(e).toMatchObject({ sexe: null, dpt: null, mesure: 'popularite', echelle: 'log' });
    expect(lireCourbes(sp('d=2A')).dpt).toBe('2A');
    expect(lireCourbes(sp('d=971')).dpt).toBe('971');
  });
  it('ne lit les orthographes regroupées que sur g=1', () => {
    expect(lireCourbes(sp('g=1')).regroupe).toBe(true);
    expect(lireCourbes(sp('g=oui')).regroupe).toBe(false);
  });
  it('ne garde en o que des prénoms de p', () => {
    expect(lireCourbes(sp('p=camille&o=camille,louise')).autres).toEqual(['CAMILLE']);
  });
  it('écrit compact et relit à l’identique', () => {
    const e = {
      prenoms: ['LOUISE', 'LÉA'],
      sexe: '2' as const,
      dpt: '75',
      mesure: 'naissances' as const,
      echelle: 'lin' as const,
      autres: ['LÉA'],
      regroupe: true,
      carte: 'LÉA'
    };
    const q = ecrireCourbes(e).toString();
    expect(decodeURIComponent(q)).toBe('p=louise,léa&s=2&d=75&m=naissances&e=lin&o=léa&g=1&c=léa');
    expect(lireCourbes(new URLSearchParams(q))).toEqual(e);
    expect(ecrireCourbes(lireCourbes(sp(''))).toString()).toBe('');
  });
});

describe('top', () => {
  it('défauts et bornes', () => {
    expect(lireTop(sp(''))).toEqual({
      annee: 2025,
      sexe: null,
      dpt: null,
      n: null,
      regroupe: false
    });
    expect(lireTop(sp('a=1850')).annee).toBe(2025);
    expect(lireTop(sp('a=1950&n=50&s=1')).annee).toBe(1950);
    expect(
      ecrireTop({ annee: 1950, sexe: '1', dpt: null, n: 50, regroupe: false }).toString()
    ).toBe('a=1950&s=1&n=50');
    expect(ecrireTop(lireTop(sp(''))).toString()).toBe('');
  });
});

describe('tendances', () => {
  it('défauts 2015 → 2025, remet les années dans l’ordre', () => {
    expect(lireTendances(sp(''))).toMatchObject({ a1: 2015, a2: 2025, sens: 'hausses' });
    expect(lireTendances(sp('a1=2020&a2=2000'))).toMatchObject({ a1: 2000, a2: 2020 });
    expect(lireTendances(sp('sens=baisses')).sens).toBe('baisses');
  });
  it('écrit compact', () => {
    const e = lireTendances(sp('a1=2000&s=2&sens=baisses'));
    expect(ecrireTendances(e).toString()).toBe('a1=2000&s=2&sens=baisses');
  });
});

describe('jumeaux', () => {
  it('un seul prénom, en clé Insee, et le sexe', () => {
    expect(lireJumeaux(sp(''))).toEqual({ prenom: null, sexe: null });
    expect(lireJumeaux(sp('p=louise,léa&s=2'))).toEqual({ prenom: 'LOUISE', sexe: '2' });
    expect(lireJumeaux(sp('p=&s=3'))).toEqual({ prenom: null, sexe: null });
  });
  it('écrit compact et relit à l’identique', () => {
    const e = { prenom: 'LÉA', sexe: '2' as const };
    const q = ecrireJumeaux(e).toString();
    expect(decodeURIComponent(q)).toBe('p=léa&s=2');
    expect(lireJumeaux(new URLSearchParams(q))).toEqual(e);
    expect(ecrireJumeaux({ prenom: null, sexe: null }).toString()).toBe('');
  });
});

describe('orthographes regroupées (g=1)', () => {
  it('se lit et s’écrit dans Top et Tendances, absent par défaut', () => {
    expect(lireTop(sp('g=1&s=1')).regroupe).toBe(true);
    expect(lireTop(sp('g=0')).regroupe).toBe(false);
    expect(ecrireTop(lireTop(sp('a=1950&s=1&g=1'))).toString()).toBe('a=1950&s=1&g=1');
    expect(lireTendances(sp('g=1')).regroupe).toBe(true);
    expect(ecrireTendances(lireTendances(sp('sens=baisses&g=1'))).toString()).toBe(
      'sens=baisses&g=1'
    );
    expect(ecrireTendances(lireTendances(sp(''))).toString()).toBe('');
  });
  it('n’est jamais recopié d’un onglet à l’autre : chaque vue garde le sien', () => {
    expect(lienVue(sp('g=1&s=2'), '/top', sp('g=1&a=1950'))).toBe('/top?g=1&a=1950&s=2');
    expect(lienVue(sp('g=1&s=2'), '/top')).toBe('/top?s=2');
  });
  it('lienCourbe : la vue d’origine impose son réglage', () => {
    expect(decodeURIComponent(lienCourbe('LÉA', '2', null, null, true))).toBe('/?p=léa&s=2&g=1');
    expect(decodeURIComponent(lienCourbe('LÉA', '2', null, sp('p=emma&g=1'), false))).toBe(
      '/?p=emma,léa&s=2'
    );
    expect(decodeURIComponent(lienCourbe('LÉA', '2', null, sp('p=emma&g=1')))).toBe(
      '/?p=emma,léa&s=2&g=1'
    );
  });
});

describe('global', () => {
  it('g=1 regroupe les orthographes, en France entière seulement', () => {
    expect(lireGlobal(sp(''))).toEqual({ dpt: null, regroupe: false });
    expect(lireGlobal(sp('g=1'))).toEqual({ dpt: null, regroupe: true });
    expect(lireGlobal(sp('d=75&g=1'))).toEqual({ dpt: '75', regroupe: false });
  });
  it('écrit compact et relit à l’identique', () => {
    expect(ecrireGlobal({ dpt: null, regroupe: true }).toString()).toBe('g=1');
    expect(ecrireGlobal({ dpt: '2A', regroupe: true }).toString()).toBe('d=2A');
    expect(ecrireGlobal({ dpt: null, regroupe: false }).toString()).toBe('');
    const e = { dpt: null, regroupe: true };
    expect(lireGlobal(ecrireGlobal(e))).toEqual(e);
  });
});

describe('lienCourbe', () => {
  it('ouvre la courbe d’un prénom en gardant sexe et zone', () => {
    expect(decodeURIComponent(lienCourbe('LÉA', '2', '75'))).toBe('/?p=léa&s=2&d=75');
  });
  it('ajoute le prénom aux courbes mémorisées, sans doublon, réglages conservés', () => {
    const souvenir = sp('p=louise,léa&s=2&e=lin&o=léa');
    expect(decodeURIComponent(lienCourbe('EMMA', '2', null, souvenir))).toBe(
      '/?p=louise,léa,emma&s=2&e=lin&o=léa'
    );
    expect(decodeURIComponent(lienCourbe('LÉA', '1', null, souvenir))).toBe(
      '/?p=louise,léa&s=1&e=lin&o=léa'
    );
  });
  it('fait de la place quand la courbe est pleine', () => {
    const souvenir = sp('p=a,b,c,d,e,f,g,h');
    expect(decodeURIComponent(lienCourbe('I', null, null, souvenir))).toBe('/?p=b,c,d,e,f,g,h,i');
  });
});

describe('vue Idées', () => {
  it('lit les défauts : toutes les tranches sauf « absent », aucun filtre', () => {
    const e = lireIdees(sp(''));
    expect(e).toMatchObject({ prenoms: [], sexe: null, tranches: '12345', dpt: null });
    expect(e.tendances).toEqual([]);
    expect(ecrireIdees(e).toString()).toBe('');
  });
  it('aller-retour de tous les paramètres', () => {
    const q = 'p=louise,alice&s=2&f=23&t=h&q=ir&ev=1980,1990&deb=a&fin=ine&l=cm&dep=29';
    expect(decodeURIComponent(ecrireIdees(lireIdees(sp(q))).toString())).toBe(q);
  });
  it('ignore les valeurs inconnues', () => {
    const e = lireIdees(sp('f=9&t=x&q=z&ev=1985,1990&l=q&dep=999x'));
    expect(e).toMatchObject({ tranches: '12345', tendances: [], profils: [], eviter: [1990] });
    expect(e.dpt).toBeNull();
  });
  it('ne lit pas `d` (vue nationale) et lienVue ne le recopie pas', () => {
    expect(lireIdees(sp('d=75')).dpt).toBeNull();
    expect(lienVue(sp('s=2&d=75'), '/idees', null, '/top')).toBe('/idees?s=2');
  });
  it('« D’autres idées comme… » garde les filtres mémorisés, remplace les prénoms', () => {
    const souvenir = sp('p=jade&s=2&f=3');
    expect(decodeURIComponent(lienIdees('LOUISE', '2', souvenir))).toBe('/idees?p=louise&s=2&f=3');
  });
});
