// Vue Idées (cycle Aide au choix, docs/CHOIX.md) : filtres et ressemblance sur
// le catalogue d'un sexe (`choix/{sexe}.json`). Fonctions pures, testées.

import { normaliser } from './normalise';
import type { CatalogueChoix, LigneChoix } from './data/types';

// --- naissances de la dernière année : six tranches (docs/CHOIX.md §2, question 3)

export interface Tranche {
  code: string;
  nom: string;
  min: number;
  max: number;
}
export const TRANCHES: Tranche[] = [
  { code: '0', nom: 'Absent', min: 0, max: 0 },
  { code: '1', nom: 'Très rare', min: 1, max: 19 },
  { code: '2', nom: 'Rare', min: 20, max: 49 },
  { code: '3', nom: 'Peu courant', min: 50, max: 199 },
  { code: '4', nom: 'Courant', min: 200, max: 999 },
  { code: '5', nom: 'Très courant', min: 1000, max: Infinity }
];
/** Par défaut, toutes les tranches sauf « absent ». */
export const TRANCHES_DEFAUT = '12345';

export function tranche(valeur: number): Tranche {
  return TRANCHES.find((t) => valeur >= t.min && valeur <= t.max) ?? TRANCHES[0];
}

// --- tendance (question 4) : t = round(100 × écart log10), seuils × 1,5

export type Tendance = 'h' | 's' | 'b';
export const TENDANCES: { code: Tendance; nom: string }[] = [
  { code: 'h', nom: 'En hausse' },
  { code: 's', nom: 'Stable' },
  { code: 'b', nom: 'En baisse' }
];
const SEUIL_TENDANCE = Math.log10(1.5);

export function classeTendance(t: number | null): Tendance | null {
  if (t === null) return null;
  const x = t / 100;
  return x >= SEUIL_TENDANCE ? 'h' : x <= -SEUIL_TENDANCE ? 'b' : 's';
}

/** Rapport entre la popularité récente et celle d'il y a cinq ans : 10^(t / 100). */
export function rapportTendance(t: number): number {
  return 10 ** (t / 100);
}

// --- profils (questions 5 à 7 ; « en décollage », cycle Carte d'identité, docs/CARTE.md §2)

export type Profil = 'i' | 'r' | 'n' | 'd';
export const PROFILS: { code: Profil; nom: string }[] = [
  { code: 'i', nom: 'Intemporel' },
  { code: 'r', nom: 'De retour' },
  { code: 'n', nom: 'Nouveau' },
  { code: 'd', nom: 'En décollage' }
];

// --- génération (question 8) : top 100 d'une décennie, bit k = décennie 1900 + 10k

export const DECENNIES = [1950, 1960, 1970, 1980, 1990, 2000, 2010];

export function dansTopDecennie(bits: number, decennie: number): boolean {
  return ((bits >> ((decennie - 1900) / 10)) & 1) === 1;
}

// --- sonorité (question 11)

export type Longueur = 'c' | 'm' | 'l';
export const LONGUEURS: { code: Longueur; nom: string; detail: string }[] = [
  { code: 'c', nom: 'Court', detail: '4 lettres ou moins' },
  { code: 'm', nom: 'Moyen', detail: '5 ou 6 lettres' },
  { code: 'l', nom: 'Long', detail: '7 lettres et plus' }
];

/** Lettres d'un prénom, sans accents, tirets ni espaces. */
export function lettres(prenom: string): string {
  return normaliser(prenom).replace(/[^a-z]/g, '');
}

export function classeLongueur(prenom: string): Longueur {
  const n = lettres(prenom).length;
  return n <= 4 ? 'c' : n <= 6 ? 'm' : 'l';
}

// --- lignes du catalogue

/** Une famille du catalogue, prête pour l'affichage. */
export interface Idee {
  cle: string;
  /** Nom de la famille pour ce sexe (graphie la plus donnée depuis 2012). */
  nom: string;
  valeur: number;
  tendance: number | null;
  profils: Profil[];
  decennies: number;
  dpt: string;
  orthographes: number;
  /** Popularité par fenêtre de 5 ans, en dixièmes de log10. */
  fenetres: number[];
}

export function lireLigne(l: LigneChoix): Idee {
  const [cle, valeur, tendance, profils, decennies, dpt, orthographes, fenetres, nom] = l;
  return {
    cle,
    nom: nom ?? cle,
    valeur,
    tendance,
    profils: [...profils] as Profil[],
    decennies,
    dpt,
    orthographes,
    fenetres
  };
}

export function lireCatalogue(c: CatalogueChoix): Idee[] {
  return c.lignes.map(lireLigne);
}

// --- ressemblance « même histoire » (question 9) : B' et noyau σ = 0,25

export const SIGMA = 0.25;

/** Fenêtres centrées (moyenne retirée), en log10. */
export function centrer(fenetres: number[]): number[] {
  const m = fenetres.reduce((s, x) => s + x, 0) / fenetres.length;
  return fenetres.map((x) => (x - m) / 10);
}

/** Distance RMS entre deux histoires centrées. */
export function distance(a: number[], b: number[]): number {
  let s = 0;
  for (let i = 0; i < a.length; i++) s += (a[i] - b[i]) ** 2;
  return Math.sqrt(s / a.length);
}

/**
 * Score de ressemblance d'une famille avec les prénoms aimés : Σ exp(−(d / σ)²), et le prénom aimé
 * le plus proche (indice dans `aimes`). Un prénom proche d'un seul des prénoms aimés compte ; proche
 * de plusieurs, il passe devant (docs/CHOIX.md §2).
 */
export function ressemblance(
  centree: number[],
  aimes: number[][]
): { score: number; proche: number } {
  let score = 0;
  let proche = -1;
  let dmin = Infinity;
  aimes.forEach((a, i) => {
    const d = distance(centree, a);
    score += Math.exp(-((d / SIGMA) ** 2));
    if (d < dmin) {
      dmin = d;
      proche = i;
    }
  });
  return { score, proche };
}

// --- filtres

export interface Criteres {
  tranches: string;
  tendances: Tendance[];
  profils: Profil[];
  /** Décennies dont le top 100 est écarté. */
  eviter: number[];
  debut: string;
  fin: string;
  longueurs: Longueur[];
  /** Département typique, `null` = indifférent. */
  dpt: string | null;
}

export function garder(idee: Idee, c: Criteres): boolean {
  if (!c.tranches.includes(tranche(idee.valeur).code)) return false;
  if (c.tendances.length) {
    const t = classeTendance(idee.tendance);
    if (!t || !c.tendances.includes(t)) return false;
  }
  if (c.profils.length && !c.profils.some((p) => idee.profils.includes(p))) return false;
  if (c.eviter.some((d) => dansTopDecennie(idee.decennies, d))) return false;
  if (c.debut || c.fin || c.longueurs.length) {
    const l = lettres(idee.nom);
    if (c.debut && !l.startsWith(lettres(c.debut))) return false;
    if (c.fin && !l.endsWith(lettres(c.fin))) return false;
    if (c.longueurs.length && !c.longueurs.includes(classeLongueur(idee.nom))) return false;
  }
  if (c.dpt && idee.dpt !== c.dpt) return false;
  return true;
}

export interface Resultat {
  idee: Idee;
  score: number;
  /** Indice du prénom aimé le plus proche, -1 sans prénom aimé. */
  proche: number;
}

/**
 * Les idées filtrées, sans les prénoms aimés (`cles`) ; classées par ressemblance avec eux s'il y en a,
 * sinon par naissances de la dernière année (ordre du catalogue).
 */
export function idees(
  catalogue: Idee[],
  centrees: Map<string, number[]>,
  aimes: string[],
  c: Criteres
): Resultat[] {
  const exclus = new Set(aimes);
  const cibles = aimes.map((k) => centrees.get(k)).filter((x): x is number[] => !!x);
  const res: Resultat[] = [];
  for (const idee of catalogue) {
    if (exclus.has(idee.cle) || !garder(idee, c)) continue;
    if (!cibles.length) {
      res.push({ idee, score: 0, proche: -1 });
      continue;
    }
    const r = ressemblance(centrees.get(idee.cle) ?? centrer(idee.fenetres), cibles);
    res.push({ idee, ...r });
  }
  if (cibles.length) res.sort((a, b) => b.score - a.score || b.idee.valeur - a.idee.valeur);
  return res;
}

/** Les départements qui ont au moins une famille typique, avec leur nombre, par code. */
export function departementsTypiques(catalogue: Idee[]): Map<string, number> {
  const n = new Map<string, number>();
  for (const i of catalogue) if (i.dpt) n.set(i.dpt, (n.get(i.dpt) ?? 0) + 1);
  return n;
}

/** Nombre de filtres actifs hors tranches (pour le bouton « Plus de filtres »). */
export function filtresActifs(c: Criteres): number {
  return (
    (c.tendances.length ? 1 : 0) +
    (c.profils.length ? 1 : 0) +
    (c.eviter.length ? 1 : 0) +
    (c.debut ? 1 : 0) +
    (c.fin ? 1 : 0) +
    (c.longueurs.length ? 1 : 0) +
    (c.dpt ? 1 : 0)
  );
}

/** « Louise », « Louise et Alice », « Louise, Alice et Rose ». */
export function enumerer(noms: string[]): string {
  if (noms.length <= 1) return noms.join('');
  return `${noms.slice(0, -1).join(', ')} et ${noms[noms.length - 1]}`;
}
