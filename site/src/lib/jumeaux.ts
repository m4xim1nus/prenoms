// Vue Similaires (nom de code Jumeaux, docs/JUMEAUX.md §4) : ce qui se
// calcule sans composant. Les voisins viennent tels quels du pipeline (noms
// seuls, dans l'ordre, dix par liste) ; le navigateur n'en garde que huit,
// un par couleur, et choisit quel sexe montrer d'abord.

import type { Serie, SeriesPrenom, Sexe } from './data/types';
import { NB_COULEURS } from './traces';

/** Voisins par liste : un par couleur validée, tous dessinés (Max, 07/09/2026 : les voisins 9 et 10 du pipeline ne sont pas affichés). */
export const NB_VOISINS = NB_COULEURS;

export type Liste = 'courbe' | 'rythme';
export const LISTES: Liste[] = ['courbe', 'rythme'];

/** Le sexe où le prénom a été le plus donné (somme des effectifs), `null` s'il n'a aucune série. */
export function sexeDominant(series: SeriesPrenom | undefined): Sexe | null {
  if (!series) return null;
  const cumul = (s: Serie | undefined) => (s ?? []).reduce((acc, p) => acc + (p ? p[0] : 0), 0);
  const g = cumul(series['1']);
  const f = cumul(series['2']);
  if (!g && !f) return null;
  return g >= f ? '1' : '2';
}

/** Les voisins affichés et dessinés, avec leur couleur (le rang dans la liste). */
export function aTracer(voisins: string[]): { prenom: string; couleur: number }[] {
  return voisins.slice(0, NB_VOISINS).map((prenom, i) => ({ prenom, couleur: i + 1 }));
}

/** Les points (année, popularité) d'une série, années absentes omises : le graphe compact y fait un trou. */
export function pointsPopularite(serie: Serie | undefined, anneeMin: number): [number, number][] {
  if (!serie) return [];
  const out: [number, number][] = [];
  serie.forEach((p, i) => {
    if (p) out.push([anneeMin + i, p[2]]);
  });
  return out;
}
