// Une « trace » = une série à dessiner : un prénom, un sexe, une couleur.
// La couleur suit le prénom : attribuée à son arrivée (la plus petite libre),
// gardée tant qu'il reste sur la courbe (docs/SPEC.md §4.5).

import type { Serie, Sexe } from './data/types';
import type { Decoupage } from './segments';

export const NB_COULEURS = 8;

export interface Trace {
  cle: string;
  prenom: string;
  sexe: Sexe;
  /** 1 … 8, jeton CSS `--s{couleur}`. */
  couleur: number;
  /** Série de l'autre sexe, tracée en pointillé. */
  autre: boolean;
  serie: Serie;
  decoupage: Decoupage;
}

/** Couleurs des prénoms présents : celles déjà attribuées sont conservées, les nouveaux prennent la plus petite libre. */
export function attribuerCouleurs(
  prenoms: string[],
  existantes: Map<string, number>
): Map<string, number> {
  const out = new Map<string, number>();
  for (const p of prenoms) {
    const c = existantes.get(p);
    if (c !== undefined) out.set(p, c);
  }
  for (const p of prenoms) {
    if (out.has(p)) continue;
    const prises = new Set(out.values());
    let c = 1;
    while (prises.has(c) && c < NB_COULEURS) c++;
    out.set(p, c);
  }
  return out;
}

export function autreSexe(sexe: Sexe): Sexe {
  return sexe === '1' ? '2' : '1';
}
