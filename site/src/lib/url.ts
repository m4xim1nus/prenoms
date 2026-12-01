// Lecture et écriture de l'état dans l'URL (docs/SPEC.md §4.2). Fonctions pures
// sur `URLSearchParams` ; l'accès à l'URL courante est dans `navigation.ts`.

import { ANNEE_MAX, ANNEE_MIN } from './data/millesime';
import type { Sexe, Zone } from './data/types';
import {
  DECENNIES,
  TRANCHES,
  TRANCHES_DEFAUT,
  type Criteres,
  type Longueur,
  type Profil,
  type Tendance
} from './idees';

export const MAX_PRENOMS = 8;
export type Mesure = 'popularite' | 'naissances';
export type Echelle = 'log' | 'lin';
export type Sens = 'hausses' | 'baisses';

/** Paramètres recopiés dans les liens des onglets. */
export const PARAMS_CONSERVES = ['s', 'd', 'n'] as const;

/** Parmi ces paramètres, ceux que chaque vue porte vraiment. */
const PARAMS_PAR_VUE: Record<string, readonly string[]> = {
  '/': ['s', 'd'],
  '/top': ['s', 'd', 'n'],
  '/tendances': ['s', 'd', 'n'],
  '/global': ['d'],
  '/similaires': ['s'], // vue nationale : elle ne porte pas `d`, donc ne l'efface jamais
  '/idees': ['s'] // nationale aussi
};

/**
 * Lien vers une autre vue. Part des derniers paramètres de cette vue
 * (`souvenir` : les prénoms des courbes survivent aux allers-retours entre
 * onglets, recette du 05/09/2026), puis y recopie `s`, `d` et `n` de la vue
 * courante, pour ceux que la vue courante porte (`depuis`) et que la vue
 * visée lit : un `/global` sans sexe ne retire pas `s`, mais revenu à la
 * France entière il retire `d` ; `/similaires`, nationale, ne reçoit jamais `d`.
 */
export function lienVue(
  courants: URLSearchParams,
  chemin: string,
  souvenir?: URLSearchParams | null,
  depuis?: string
): string {
  const params = new URLSearchParams(souvenir ?? undefined);
  const portes = (depuis && PARAMS_PAR_VUE[depuis]) || PARAMS_CONSERVES;
  const lus = PARAMS_PAR_VUE[chemin] ?? PARAMS_CONSERVES;
  for (const cle of PARAMS_CONSERVES) {
    // Recopié seulement si la vue courante le porte et que la vue visée le lit.
    if (!portes.includes(cle) || !lus.includes(cle)) continue;
    const v = courants.get(cle);
    if (v !== null) params.set(cle, v);
    else params.delete(cle);
  }
  return avecParams(chemin, params);
}

export function avecParams(chemin: string, params: URLSearchParams): string {
  const q = params.toString();
  return q ? `${chemin}?${q}` : chemin;
}

// --- prénoms : clés Insee en majuscules accentuées ↔ URL en minuscules accentuées

export function prenomVersUrl(prenom: string): string {
  return prenom.toLowerCase();
}
export function urlVersPrenom(texte: string): string {
  return texte.toUpperCase();
}

function lirePrenoms(texte: string | null, max = MAX_PRENOMS): string[] {
  if (!texte) return [];
  const vus = new Set<string>();
  const prenoms: string[] = [];
  for (const morceau of texte.split(',')) {
    const p = urlVersPrenom(morceau.trim());
    if (p && !vus.has(p)) {
      vus.add(p);
      prenoms.push(p);
    }
  }
  return prenoms.slice(0, max);
}

function ecrirePrenoms(prenoms: string[]): string {
  return prenoms.map(prenomVersUrl).join(',');
}

// --- paramètres élémentaires

function lireSexe(v: string | null): Sexe | null {
  return v === '1' || v === '2' ? v : null;
}

function lireDpt(v: string | null): Zone {
  return v && /^(\d{2,3}|2A|2B)$/.test(v) ? v : null;
}

function lireAnnee(v: string | null, defaut: number): number {
  const n = Number(v);
  return v !== null && Number.isInteger(n) && n >= ANNEE_MIN && n <= ANNEE_MAX ? n : defaut;
}

function lireN(v: string | null): number | null {
  const n = Number(v);
  return v !== null && Number.isInteger(n) && n > 0 ? n : null;
}

function lireChoix<T extends string>(v: string | null, choix: readonly T[], defaut: T): T {
  return (choix as readonly string[]).includes(v ?? '') ? (v as T) : defaut;
}

function poser(params: URLSearchParams, cle: string, valeur: string | null | undefined): void {
  if (valeur !== null && valeur !== undefined && valeur !== '') params.set(cle, valeur);
}

// --- vue Courbes (`/`)

export interface EtatCourbes {
  prenoms: string[];
  sexe: Sexe | null;
  dpt: Zone;
  mesure: Mesure;
  echelle: Echelle;
  /** Prénoms dont la série de l'autre sexe est ajoutée (sous-ensemble de `prenoms`). */
  autres: string[];
  /** Orthographes regroupées (familles K3, cycle Graphies, `g=1`) ; sans effet en département. */
  regroupe: boolean;
  /** Prénom dont la carte d'identité est ouverte (`c`, un prénom de `prenoms`, cycle Carte d'identité). */
  carte: string | null;
}

export function lireCourbes(sp: URLSearchParams): EtatCourbes {
  const prenoms = lirePrenoms(sp.get('p'));
  return {
    prenoms,
    sexe: lireSexe(sp.get('s')),
    dpt: lireDpt(sp.get('d')),
    mesure: lireChoix(sp.get('m'), ['popularite', 'naissances'], 'popularite'),
    echelle: lireChoix(sp.get('e'), ['log', 'lin'], 'log'),
    autres: lirePrenoms(sp.get('o')).filter((p) => prenoms.includes(p)),
    regroupe: sp.get('g') === '1',
    carte: lirePrenoms(sp.get('c'), 1).find((p) => prenoms.includes(p)) ?? null
  };
}

export function ecrireCourbes(e: EtatCourbes): URLSearchParams {
  const params = new URLSearchParams();
  poser(params, 'p', ecrirePrenoms(e.prenoms));
  poser(params, 's', e.sexe);
  poser(params, 'd', e.dpt);
  if (e.mesure !== 'popularite') params.set('m', e.mesure);
  if (e.echelle !== 'log') params.set('e', e.echelle);
  poser(params, 'o', ecrirePrenoms(e.autres.filter((p) => e.prenoms.includes(p))));
  if (e.regroupe) params.set('g', '1');
  if (e.carte && e.prenoms.includes(e.carte)) params.set('c', prenomVersUrl(e.carte));
  return params;
}

// --- vue Top (`/top`)

export interface EtatTop {
  annee: number;
  sexe: Sexe | null;
  dpt: Zone;
  /** Taille de liste demandée, `null` = défaut de la zone (`meta.listes`). */
  n: number | null;
  /** Orthographes regroupées (familles K3, `g=1`) ; sans effet en département. */
  regroupe: boolean;
}

export function lireTop(sp: URLSearchParams): EtatTop {
  return {
    annee: lireAnnee(sp.get('a'), ANNEE_MAX),
    sexe: lireSexe(sp.get('s')),
    dpt: lireDpt(sp.get('d')),
    n: lireN(sp.get('n')),
    regroupe: sp.get('g') === '1'
  };
}

export function ecrireTop(e: EtatTop): URLSearchParams {
  const params = new URLSearchParams();
  if (e.annee !== ANNEE_MAX) params.set('a', String(e.annee));
  poser(params, 's', e.sexe);
  poser(params, 'd', e.dpt);
  poser(params, 'n', e.n === null ? null : String(e.n));
  if (e.regroupe) params.set('g', '1');
  return params;
}

// --- vue Tendances (`/tendances`)

export const TENDANCES_A1 = 2015;

export interface EtatTendances {
  a1: number;
  a2: number;
  sexe: Sexe | null;
  dpt: Zone;
  n: number | null;
  sens: Sens;
  /** Orthographes regroupées (familles K3, `g=1`) ; sans effet en département. */
  regroupe: boolean;
}

export function lireTendances(sp: URLSearchParams): EtatTendances {
  let a1 = lireAnnee(sp.get('a1'), TENDANCES_A1);
  let a2 = lireAnnee(sp.get('a2'), ANNEE_MAX);
  if (a1 > a2) [a1, a2] = [a2, a1];
  return {
    a1,
    a2,
    sexe: lireSexe(sp.get('s')),
    dpt: lireDpt(sp.get('d')),
    n: lireN(sp.get('n')),
    sens: lireChoix(sp.get('sens'), ['hausses', 'baisses'], 'hausses'),
    regroupe: sp.get('g') === '1'
  };
}

export function ecrireTendances(e: EtatTendances): URLSearchParams {
  const params = new URLSearchParams();
  if (e.a1 !== TENDANCES_A1) params.set('a1', String(e.a1));
  if (e.a2 !== ANNEE_MAX) params.set('a2', String(e.a2));
  poser(params, 's', e.sexe);
  poser(params, 'd', e.dpt);
  poser(params, 'n', e.n === null ? null : String(e.n));
  if (e.sens !== 'hausses') params.set('sens', e.sens);
  if (e.regroupe) params.set('g', '1');
  return params;
}

// --- vue globale (`/global`)

export interface EtatGlobal {
  dpt: Zone;
  /** Orthographes regroupées (familles K3, `g=1`, comme dans Courbes) ; France entière seulement. */
  regroupe: boolean;
}

export function lireGlobal(sp: URLSearchParams): EtatGlobal {
  const dpt = lireDpt(sp.get('d'));
  return { dpt, regroupe: dpt === null && sp.get('g') === '1' };
}

export function ecrireGlobal(e: EtatGlobal): URLSearchParams {
  const params = new URLSearchParams();
  poser(params, 'd', e.dpt);
  if (e.regroupe && e.dpt === null) params.set('g', '1');
  return params;
}

// --- vue Jumeaux (`/similaires`) : un seul prénom, France entière

export interface EtatJumeaux {
  prenom: string | null;
  sexe: Sexe | null;
}

export function lireJumeaux(sp: URLSearchParams): EtatJumeaux {
  return { prenom: lirePrenoms(sp.get('p'), 1)[0] ?? null, sexe: lireSexe(sp.get('s')) };
}

export function ecrireJumeaux(e: EtatJumeaux): URLSearchParams {
  const params = new URLSearchParams();
  poser(params, 'p', e.prenom === null ? null : prenomVersUrl(e.prenom));
  poser(params, 's', e.sexe);
  return params;
}

// --- vue Idées (`/idees`, cycle Aide au choix) : prénoms aimés et filtres, France entière

export interface EtatIdees extends Criteres {
  /** Prénoms aimés, tels que choisis (graphies K2), 8 au plus. */
  prenoms: string[];
  sexe: Sexe | null;
}

/** Lettres de `v` qui sont dans `permis`, sans doublon, dans l'ordre de `permis`. */
function lireCodes<T extends string>(v: string | null, permis: readonly T[]): T[] {
  return v ? permis.filter((c) => v.includes(c)) : [];
}

function lireTexte(v: string | null): string {
  return (v ?? '').trim().slice(0, 12);
}

const CODES_TRANCHES = TRANCHES.map((t) => t.code);

export function lireIdees(sp: URLSearchParams): EtatIdees {
  const f = sp.get('f');
  const tranches = f === null ? TRANCHES_DEFAUT : lireCodes(f, CODES_TRANCHES).join('');
  return {
    prenoms: lirePrenoms(sp.get('p')),
    sexe: lireSexe(sp.get('s')),
    tranches: tranches || TRANCHES_DEFAUT,
    tendances: lireCodes<Tendance>(sp.get('t'), ['h', 's', 'b']),
    profils: lireCodes<Profil>(sp.get('q'), ['i', 'r', 'n', 'd']),
    eviter: (sp.get('ev') ?? '')
      .split(',')
      .map(Number)
      .filter((d) => DECENNIES.includes(d)),
    debut: lireTexte(sp.get('deb')),
    fin: lireTexte(sp.get('fin')),
    longueurs: lireCodes<Longueur>(sp.get('l'), ['c', 'm', 'l']),
    dpt: lireDpt(sp.get('dep'))
  };
}

export function ecrireIdees(e: EtatIdees): URLSearchParams {
  const params = new URLSearchParams();
  poser(params, 'p', ecrirePrenoms(e.prenoms));
  poser(params, 's', e.sexe);
  if (e.tranches !== TRANCHES_DEFAUT) poser(params, 'f', e.tranches);
  poser(params, 't', e.tendances.join(''));
  poser(params, 'q', e.profils.join(''));
  poser(params, 'ev', [...e.eviter].sort().join(','));
  poser(params, 'deb', e.debut.trim());
  poser(params, 'fin', e.fin.trim());
  poser(params, 'l', e.longueurs.join(''));
  poser(params, 'dep', e.dpt);
  return params;
}

/**
 * Lien vers la vue Idées « comme ce prénom » (depuis Similaires) : les filtres mémorisés de la vue
 * (`souvenir`), le sexe donné, et ce seul prénom aimé.
 */
export function lienIdees(prenom: string, sexe: Sexe, souvenir?: URLSearchParams | null): string {
  const etat = lireIdees(souvenir ?? new URLSearchParams());
  return avecParams('/idees', ecrireIdees({ ...etat, prenoms: [prenom], sexe }));
}

/**
 * Lien vers la vue Courbes avec un prénom ajouté (depuis un top ou une
 * tendance) aux prénoms déjà tracés (`souvenir`, derniers paramètres de `/`) ;
 * si la courbe est pleine, le plus ancien cède sa place. `regroupe` (vue d'origine
 * en orthographes regroupées, France entière) s'impose au réglage mémorisé des courbes.
 */
export function lienCourbe(
  prenom: string,
  sexe: Sexe | null,
  dpt: Zone,
  souvenir?: URLSearchParams | null,
  regroupe?: boolean,
  carte?: boolean
): string {
  const etat = lireCourbes(souvenir ?? new URLSearchParams());
  let prenoms = etat.prenoms.filter((p) => p !== prenom);
  if (prenoms.length >= MAX_PRENOMS) prenoms = prenoms.slice(prenoms.length - MAX_PRENOMS + 1);
  prenoms.push(prenom);
  return avecParams(
    '/',
    ecrireCourbes({
      ...etat,
      prenoms,
      sexe,
      dpt,
      regroupe: regroupe ?? etat.regroupe,
      carte: carte ? prenom : etat.carte
    })
  );
}
